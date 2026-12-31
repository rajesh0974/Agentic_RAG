"use client";
import { useEffect, useState } from "react";
import { api } from "../lib/client";
import { destination } from "../lib/site";
import { useLanguage } from "../lib/language";
import Brand from "./Brand";
import Theme from "./Theme";
export const accountFields = [
  ["student_name", "Full name"],
  ["reg_no", "Registration number"],
  ["college", "College"],
  ["department", "Department"],
  ["course", "Course"],
  ["class_assignment", "Class / section (optional)"],
  ["phone", "Phone number"],
  ["email", "Campus email"],
];
export function DetailsFields() {
  const { tr } = useLanguage();
  return accountFields.map(([key, label]) => (
    <label key={key}>
      {tr(label)}
      <input
        name={key}
        type={key === "email" ? "email" : key === "phone" ? "tel" : "text"}
        required={key !== "class_assignment"}
        minLength={key === "phone" ? 7 : 2}
      />
    </label>
  ));
}
const titles = {
  login: "Welcome back",
  register: "Create a student account",
  "forgot-password": "Recover your account",
  "reset-password": "Set a new password",
  "change-password": "Change your password",
};
function Password({ name, label, strong }) {
  const { tr } = useLanguage();
  const [show, set] = useState(false),
    [caps, warn] = useState(false);
  return (
    <label>
      {tr(label)}
      <span className="password">
        <input
          name={name}
          autoComplete={strong ? "new-password" : "current-password"}
          required
          maxLength={128}
          minLength={strong ? 8 : 1}
          pattern={
            strong ? "(?=.*[a-z])(?=.*[A-Z])(?=.*[0-9]).{8,}" : undefined
          }
          title={
            strong
              ? "Use 8 or more characters with uppercase, lowercase and a number"
              : undefined
          }
          type={show ? "text" : "password"}
          onKeyUp={(e) => warn(e.getModifierState("CapsLock"))}
          onBlur={() => warn(false)}
        />
        <button
          type="button"
          aria-label={show ? "Hide password" : "Show password"}
          onClick={() => set(!show)}
        >
          {tr(show ? "Hide" : "Show")}
        </button>
      </span>
      {caps && <small>{tr("Caps Lock is on")}</small>}
    </label>
  );
}
export default function Auth({ mode }) {
  const { tr, language, toggle } = useLanguage();
  const [busy, setBusy] = useState(false),
    [error, setError] = useState(""),
    [note, setNote] = useState(""),
    [until, lock] = useState(0),
    [remaining, tick] = useState(0);
  const login = mode === "login",
    reg = mode === "register",
    forgot = mode === "forgot-password",
    change = mode === "change-password",
    reset = mode === "reset-password";
  useEffect(() => {
    const q = new URLSearchParams(location.search);
    if (q.get("reason") === "expired")
      setNote("Your session expired. Please sign in again.");
    if (q.has("reset"))
      setNote("Password updated. Sign in with your new password.");
    if (q.has("registered"))
      setNote("Your student account is ready. Sign in to continue.");
  }, []);
  useEffect(() => {
    if (!until) return;
    const update = () =>
      tick(Math.max(0, Math.ceil((until - Date.now()) / 1000)));
    update();
    const id = setInterval(update, 500);
    return () => clearInterval(id);
  }, [until]);
  async function submit(e) {
    e.preventDefault();
    const form = e.currentTarget;
    const data = Object.fromEntries(new FormData(form));
    setError("");
    setNote("");
    if (data.confirm && data.confirm !== (data.new_password || data.password)) {
      setError("Passwords must match.");
      form.elements.confirm.focus();
      return;
    }
    delete data.confirm;
    if (!data.class_assignment) delete data.class_assignment;
    if (login) data.remember = Boolean(data.remember);
    if (reset)
      data.token = new URLSearchParams(location.search).get("token") || "";
    setBusy(true);
    try {
      const result = await api("auth/" + mode, "POST", data, false);
      if (login)
        location.replace(
          destination(result, new URLSearchParams(location.search).get("next")),
        );
      else if (forgot) setNote(result.message);
      else location.replace(reg ? "/login?registered=1" : "/login?reset=ok");
    } catch (err) {
      setError(err.message);
      if (err.retry) lock(Date.now() + 1000 * err.retry);
      if (login && err.status === 401) {
        form.elements.password.value = "";
        form.elements.password.focus();
      }
    } finally {
      setBusy(false);
    }
  }
  return (
    <>
      <header className="bar">
        <Brand />
        <div className="actions">
          <button onClick={toggle}>
            {language === "en" ? "తెలుగు" : "English"}
          </button>
          <Theme />
        </div>
      </header>
      <main className="authwrap">
        <aside className="showcase">
          <div className="kicker">CAMPUS WORKSPACE</div>
          <h1>
            Knowledge,
            <br />
            <em>on record.</em>
          </h1>
          <p>
            Your college documents, class updates and academic calendar in one
            place.
          </p>
          <div className="citation">
            ▤ &nbsp; Source-grounded campus assistant
          </div>
        </aside>
        <section className="panel">
          <h2>{tr(titles[mode])}</h2>
          <p>
            {tr(
              login
                ? "Sign in with your campus account."
                : forgot
                  ? "Enter the identifier linked to your college account."
                  : reg
                    ? "Use the details on your college record."
                    : "Use at least eight characters, an uppercase letter, a lowercase letter and a number.",
            )}
          </p>
          <form onSubmit={submit}>
            {(login || forgot) && (
              <label>
                {tr("Email or registration number")}
                <input
                  name="identifier"
                  autoComplete="username"
                  minLength={2}
                  required
                  autoFocus
                />
              </label>
            )}
            {reg && <DetailsFields />}
            {change && (
              <Password name="current_password" label="Current password" />
            )}
            {!forgot && (
              <Password
                strong={!login}
                name={change || reset ? "new_password" : "password"}
                label={change || reset ? "New password" : "Password"}
              />
            )}
            {!login && !forgot && (
              <Password strong name="confirm" label="Confirm password" />
            )}
            {login && (
              <div className="between">
                <label className="check">
                  <input type="checkbox" name="remember" /> {tr("Remember me")}
                </label>
                <a href="/forgot-password">{tr("Forgot password?")}</a>
              </div>
            )}
            {error && (
              <p role="alert" className="error">
                {error}
              </p>
            )}
            {note && (
              <p role="status" className="notice">
                {note}
              </p>
            )}
            <button className="primary" disabled={busy || remaining > 0}>
              {remaining
                ? "Try again in " + remaining + "s"
                : tr(
                    busy
                      ? "Please wait…"
                      : login
                        ? "Sign in ↗"
                        : forgot
                          ? "Send reset link"
                          : reg
                            ? "Create account"
                            : "Update password",
                  )}
            </button>
          </form>
          <div className="formfoot">
            {login ? (
              <a href="/register">{tr("Create a student account")}</a>
            ) : (
              <a href="/login">{tr("Back to sign in")}</a>
            )}
            {reset && <a href="/forgot-password">Request another link</a>}
            {change && (
              <button
                onClick={async () => {
                  await api("auth/logout", "POST", {}, false);
                  location.replace("/login");
                }}
              >
                Sign out
              </button>
            )}
          </div>
        </section>
      </main>
    </>
  );
}
