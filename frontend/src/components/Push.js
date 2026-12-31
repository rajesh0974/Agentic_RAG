"use client";
import { useState, useEffect } from "react";
import { api } from "../lib/client";
const config = {
  apiKey: process.env.NEXT_PUBLIC_FIREBASE_API_KEY,
  appId: process.env.NEXT_PUBLIC_FIREBASE_APP_ID,
  projectId: process.env.NEXT_PUBLIC_FIREBASE_PROJECT_ID,
  messagingSenderId: process.env.NEXT_PUBLIC_FIREBASE_MESSAGING_SENDER_ID,
};
export default function Push({ reload }) {
  const [msg, set] = useState(""),
    [busy, wait] = useState(false);
  useEffect(() => {
    if (!("serviceWorker" in navigator)) return;
    const update = (e) => {
      if (e.data === "notice") {
        set("A campus notice has arrived.");
        reload();
      }
    };
    navigator.serviceWorker.addEventListener("message", update);
    return () => navigator.serviceWorker.removeEventListener("message", update);
  }, [reload]);
  async function enable() {
    wait(true);
    try {
      if (!("Notification" in window) || !("serviceWorker" in navigator))
        throw Error("Push notifications are unavailable in this browser.");
      if ((await Notification.requestPermission()) !== "granted")
        throw Error(
          "Enable notifications in your browser permissions to receive alerts.",
        );
      const { initializeApp, getApps } = await import(
        /* webpackIgnore: true */ "https://www.gstatic.com/firebasejs/11.10.0/firebase-app.js"
      );
      const { getMessaging, getToken, onMessage } = await import(
        /* webpackIgnore: true */ "https://www.gstatic.com/firebasejs/11.10.0/firebase-messaging.js"
      );
      const app = getApps()[0] || initializeApp(config);
      const messaging = getMessaging(app);
      const token = await getToken(messaging, {
        serviceWorkerRegistration: await navigator.serviceWorker.ready,
        vapidKey: process.env.NEXT_PUBLIC_FIREBASE_VAPID_KEY,
      });
      await api("devices/fcm-token", "POST", { token });
      onMessage(messaging, () => {
        set("A campus notice has arrived.");
        reload();
      });
      set("Campus alerts enabled for this device.");
    } catch (e) {
      set(e.message);
    } finally {
      wait(false);
    }
  }
  return config.apiKey ? (
    <div>
      <button onClick={enable} disabled={busy}>
        Enable device notifications
      </button>
      <p role="status">{msg}</p>
    </div>
  ) : null;
}
