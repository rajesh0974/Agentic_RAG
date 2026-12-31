export const base = (
  process.env.API_BASE_URL ||
  process.env.NEXT_PUBLIC_API_URL ||
  "http://127.0.0.1:8000"
).replace(/\/$/, "");
export function sessionCookies(response, session, remember) {
  const options = {
    httpOnly: true,
    sameSite: "lax",
    secure:
      process.env.NODE_ENV === "production" &&
      process.env.COOKIE_SECURE !== "false",
    path: "/",
  };
  for (const [key, value] of Object.entries({
    access_token: session.access_token,
    refresh_token: session.refresh_token,
    persistent: remember ? "1" : "0",
  })) {
    response.cookies.set(
      key,
      value,
      remember ? { ...options, maxAge: session.refresh_expires_in } : options,
    );
  }
  return response;
}
export function clearSession(response) {
  for (const key of ["access_token", "refresh_token", "persistent"])
    response.cookies.delete(key);
  return response;
}
