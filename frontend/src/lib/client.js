let renewal;
export async function api(path, method = "GET", payload, retry = true) {
  const multipart = payload instanceof FormData;
  const res = await fetch("/api/" + path, {
    method,
    cache: "no-store",
    headers:
      payload && !multipart ? { "Content-Type": "application/json" } : {},
    body: multipart ? payload : JSON.stringify(payload),
  });
  if (
    res.status === 401 &&
    retry &&
    ![
      "auth/login",
      "auth/refresh",
      "auth/change-password",
      "auth/reset-password",
      "auth/forgot-password",
    ].includes(path)
  ) {
    renewal ??= fetch("/api/auth/refresh", { method: "POST" }).finally(() => {
      renewal = null;
    });
    if ((await renewal).ok) return api(path, method, payload, false);
    location.replace(
      "/login?reason=expired&next=" + encodeURIComponent(location.pathname),
    );
  }
  if (res.ok && path === "workspace/stream") return res.body;
  if (res.status === 204) return null;
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const message = Array.isArray(data.detail)
      ? data.detail
          .map((e) => e.loc.slice(1).join(".") + " " + e.msg)
          .join(". ")
      : data.detail;
    throw Object.assign(new Error(message || "Request failed. Try again."), {
      status: res.status,
      retry: Number(res.headers.get("Retry-After")),
    });
  }
  return data;
}
