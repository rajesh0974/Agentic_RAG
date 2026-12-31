import { test, expect } from "@playwright/test";
async function login(page, role, password = "CampusTest123") {
  await page
    .getByLabel("Email or registration number")
    .fill(
      role === "student" ? "E2E-student" : "e2e-" + role + "@example.invalid",
    );
  await page.locator("input[name=password]").fill(password);
  await page.getByRole("button", { name: "Sign in ↗" }).click();
}
for (const [role, home] of Object.entries({
  student: "chat",
  admin: "admin",
  class_coordinator: "coordinator",
  hod: "faculty",
  faculty: "faculty",
})) {
  test(role + " login and role redirect", async ({ page, context }) => {
    await page.goto("/login?next=//example.invalid");
    await login(page, role);
    await expect(page).toHaveURL(new RegExp("/" + home + "$"));
    expect(
      (await context.cookies()).find((c) => c.name === "access_token").httpOnly,
    ).toBeTruthy();
    if (role === "student") {
      await page.goto("/admin");
      await expect(page).toHaveURL(/\/chat$/);
    }
  });
}
test("protected return path and renewal", async ({ page, context }) => {
  await page.goto("/calendar");
  await expect(page).toHaveURL(/login\?next=/);
  await login(page, "student");
  await expect(page).toHaveURL(/\/calendar$/);
  await expect(page.getByRole("button", { name: "Sign out" })).toBeVisible();
  await context.clearCookies({ name: "access_token" });
  await page.goto("/history");
  await expect(page.getByLabel("Search your conversations")).toBeVisible();
  await context.clearCookies({ name: "access_token" });
  await context.addCookies([
    { name: "refresh_token", value: "expired", url: "http://127.0.0.1:18862" },
  ]);
  await page.goto("/calendar");
  await expect(page).toHaveURL(/reason=expired/);
});
test("mobile validation, keyboard and password visibility", async ({
  page,
}) => {
  await page.setViewportSize({ width: 360, height: 740 });
  await page.goto("/login");
  const id = page.getByLabel("Email or registration number");
  await page.getByRole("button", { name: "Sign in ↗" }).click();
  await expect(id).toBeFocused();
  await page.keyboard.press("Tab");
  await expect(page.locator("input[name=password]")).toBeFocused();
  await page
    .locator("input[name=password]")
    .dispatchEvent("keyup", { modifierCapsLock: true });
  await expect(page.getByText("Caps Lock is on")).toBeVisible();
  await page.keyboard.press("Tab");
  await page.keyboard.press("Enter");
  await expect(page.locator("input[name=password]")).toHaveAttribute(
    "type",
    "text",
  );
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBeTruthy();
});
test("wrong password, lockout and countdown", async ({ page }) => {
  await page.goto("/login");
  for (let i = 0; i < 5; i++) {
    await login(page, "faculty", "Wrong1234");
    if (i < 4) {
      await expect(page.locator("form [role=alert]")).toContainText(
        "Incorrect",
      );
      await expect(page.locator("input[name=password]")).toBeFocused();
    }
  }
  await expect(
    page.getByRole("button", { name: /Try again in/ }),
  ).toBeDisabled();
});
