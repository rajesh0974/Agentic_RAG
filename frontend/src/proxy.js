import { NextResponse } from "next/server";
import { base, sessionCookies } from "./lib/backend";
import { destination, permitted } from "./lib/site";
export async function proxy(req) {
  const path = req.nextUrl.pathname;
  const login = path === "/login" || path === "/register";
  const access = req.cookies.get("access_token")?.value;
  const refresh = req.cookies.get("refresh_token")?.value;
  let user, session;
  try {
    if (access) {
      const me = await fetch(base + "/auth/me", {
        headers: { Authorization: "Bearer " + access },
        cache: "no-store",
      });
      if (me.ok) user = await me.json();
      else if (me.status !== 401) throw Error();
    }
    if (!user && refresh) {
      const r = await fetch(base + "/auth/refresh", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ refresh_token: refresh }),
        cache: "no-store",
      });
      if (r.ok) user = session = await r.json();
      else if (r.status !== 401) throw Error();
    }
  } catch {
    return new Response("Campus API unavailable. Refresh to retry.", {
      status: 503,
    });
  }
  let url;
  if (!user && !login) {
    url = new URL("/login", req.url);
    url.searchParams.set("next", path);
    if (access || refresh) url.searchParams.set("reason", "expired");
  } else if (
    user &&
    (login ||
      (user.must_change_password && path !== "/change-password") ||
      (!permitted(path, user.role) && path !== "/change-password"))
  ) {
    url = new URL(destination(user), req.url);
  }
  const response = url
    ? NextResponse.redirect(
        new URL(
          url.pathname + url.search,
          process.env.PUBLIC_APP_ORIGIN ||
            req.nextUrl.protocol + "//" + req.headers.get("host"),
        ),
      )
    : NextResponse.next();
  response.headers.set("Cache-Control", "private, no-store");
  return session
    ? sessionCookies(
        response,
        session,
        req.cookies.get("persistent")?.value === "1",
      )
    : response;
}
export const config = {
  matcher: [
    "/login",
    "/register",
    "/change-password",
    "/chat/:path*",
    "/history",
    "/calendar",
    "/notifications",
    "/profile",
    "/coordinator/:path*",
    "/faculty",
    "/admin/:path*",
  ],
};
