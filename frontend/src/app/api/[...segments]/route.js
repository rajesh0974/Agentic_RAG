import { NextResponse } from "next/server";
import { base, sessionCookies, clearSession } from "../../../lib/backend";

const routes =
  /^(devices\/fcm-token|auth\/(sessions(?:\/(?:close-others|extend))?|login|refresh|logout|forgot-password|change-password|reset-password|register|me|notices|dashboard|admin\/users(?:\/\d+\/(?:role|status))?|coordinator\/(?:class\/users|notices)|hod\/(?:department|users\/\d+\/class-assignment))|rag\/admin\/documents|workspace\/(department|stream|notices(?:\/\d+(?:\/(?:read|resend))?)?|manage\/(supersede|settings|import|evaluation|feedback\/\d+)|sources\/\d+|messages|feedback|events(?:\/\d+)?|admin\/(queries|feedback|documents)))$/;
async function handle(req, context) {
  const path = (await context.params).segments.join("/");
  if (!routes.test(path)) return new Response(null, { status: 404 });
  if (
    req.method !== "GET" &&
    req.headers.get("origin") &&
    req.headers.get("origin") !==
      (process.env.PUBLIC_APP_ORIGIN ||
        req.nextUrl.protocol + "//" + req.headers.get("host"))
  )
    return new Response(null, { status: 403 });
  let body = req.body,
    type = req.headers.get("content-type"),
    remember = req.cookies.get("persistent")?.value === "1";
  const token = req.cookies.get("access_token")?.value;
  if (path === "auth/login") {
    const form = await req.json();
    remember = form.remember === true;
    body = JSON.stringify(form);
    type = "application/json";
  }
  if (["auth/logout", "auth/refresh"].includes(path)) {
    body = JSON.stringify({
      refresh_token: req.cookies.get("refresh_token")?.value || "",
    });
    type = "application/json";
  }
  try {
    const upstream = await fetch(base + "/" + path + req.nextUrl.search, {
      method: req.method,
      headers: {
        ...(type && { "Content-Type": type }),
        ...(token && { Authorization: "Bearer " + token }),
      },
      body,
      duplex: "half",
      cache: "no-store",
      redirect: "error",
    });
    const headers = {
      "Cache-Control": "no-store",
      "Content-Type":
        upstream.headers.get("content-type") || "application/json",
    };
    const retry = upstream.headers.get("retry-after");
    if (retry) headers["Retry-After"] = retry;
    if (upstream.ok && ["auth/login", "auth/refresh"].includes(path)) {
      const session = await upstream.json();
      return sessionCookies(
        NextResponse.json(
          {
            role: session.role,
            must_change_password: session.must_change_password,
          },
          { headers },
        ),
        session,
        remember,
      );
    }
    const response = new NextResponse(upstream.body, {
      status: upstream.status,
      headers,
    });
    return path === "auth/logout" ||
      (upstream.ok && path === "auth/change-password")
      ? clearSession(response)
      : response;
  } catch {
    return NextResponse.json(
      { detail: "Campus API is unavailable. Try again shortly." },
      { status: 503 },
    );
  }
}
export { handle as GET, handle as POST, handle as PATCH, handle as DELETE };
