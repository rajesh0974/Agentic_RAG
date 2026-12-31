"use client";
import { useEffect, useState } from "react";
import { api } from "../lib/client";
export default function Sessions({ profile = false }) {
  const [rows, setRows] = useState([]),
    [expires, setExpiry] = useState(0),
    [near, warn] = useState(false),
    [error, setError] = useState("");
  useEffect(() => {
    let current = true;
    api("auth/sessions")
      .then((items) => {
        if (current) {
          setRows(items);
          setExpiry(Date.parse(items.find((s) => s.current)?.expires || ""));
        }
      })
      .catch((e) => {
        if (current) setError(e.message);
      });
    return () => {
      current = false;
    };
  }, []);
  useEffect(() => {
    if (!expires) return;
    const handle = setTimeout(
      () => warn(true),
      Math.max(0, expires - Date.now() - 120000),
    );
    return () => clearTimeout(handle);
  }, [expires]);
  async function act(action) {
    try {
      setError("");
      if (action === "extend") {
        const r = await api("auth/sessions/extend", "POST", {});
        setExpiry(Date.parse(r.expires));
        warn(false);
      } else if (action === "close") {
        await api("auth/sessions/close-others", "POST", {});
        setRows(rows.filter((s) => s.current));
      } else {
        await api("auth/logout", "POST", {}, false);
        location.replace("/login");
      }
    } catch (e) {
      setError(e.message);
    }
  }
  return (
    <>
      {profile && (
        <section>
          <h3>Active sessions</h3>
          {rows.map((s, i) => (
            <p key={i}>
              {s.current ? "This session" : "Other session"} · Expires{" "}
              {new Date(s.expires).toLocaleString()}
            </p>
          ))}
          {rows.some((s) => !s.current) && (
            <button onClick={() => act("close")}>
              Sign out other sessions
            </button>
          )}
        </section>
      )}
      {near && (
        <dialog open aria-label="Session ending">
          <h3>Still there?</h3>
          <p>Your campus session is about to expire.</p>
          <button onClick={() => act("extend")}>Stay signed in</button>
          <button onClick={() => act("logout")}>Sign out</button>
        </dialog>
      )}
      {(near || profile) && error && <p role="alert">{error}</p>}
    </>
  );
}
