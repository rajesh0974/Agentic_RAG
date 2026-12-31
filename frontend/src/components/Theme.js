"use client";
import { useEffect, useState } from "react";
export default function Theme() {
  const [light, set] = useState(false);
  useEffect(() => {
    const value = localStorage.getItem("campus-theme") === "light";
    set(value);
    document.documentElement.dataset.theme = value ? "light" : "dark";
  }, []);
  return (
    <button
      className="subtle"
      aria-label="Switch color theme"
      onClick={() => {
        set(!light);
        document.documentElement.dataset.theme = light ? "dark" : "light";
        localStorage.setItem("campus-theme", light ? "dark" : "light");
      }}
    >
      {light ? "☾" : "☼"}
    </button>
  );
}
