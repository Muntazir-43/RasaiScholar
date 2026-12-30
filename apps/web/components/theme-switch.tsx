"use client";

import { useSyncExternalStore } from "react";
import { Moon, Sun } from "lucide-react";
import { Button } from "@/components/ui/button";

const THEME_EVENT = "rasaischolar:theme";
const STORAGE_KEY = "rasaischolar-theme";

function subscribe(onChange: () => void) {
  function onStorage(event: StorageEvent) {
    if (event.key !== STORAGE_KEY && event.key !== null) return;
    const fallback = matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
    document.documentElement.dataset.theme =
      event.newValue === "dark" || event.newValue === "light" ? event.newValue : fallback;
    onChange();
  }
  const preference = matchMedia("(prefers-color-scheme: dark)");
  function onPreference() {
    try { if (localStorage.getItem(STORAGE_KEY)) return; } catch { /* Storage can be disabled. */ }
    document.documentElement.dataset.theme = preference.matches ? "dark" : "light";
    onChange();
  }
  window.addEventListener(THEME_EVENT, onChange);
  window.addEventListener("storage", onStorage);
  preference.addEventListener("change", onPreference);
  return () => {
    window.removeEventListener(THEME_EVENT, onChange);
    window.removeEventListener("storage", onStorage);
    preference.removeEventListener("change", onPreference);
  };
}

function currentTheme() {
  return document.documentElement.dataset.theme === "dark" ? "dark" : "light";
}

export function ThemeSwitch({ labeled = false }: { labeled?: boolean }) {
  const theme = useSyncExternalStore(subscribe, currentTheme, () => "light");
  const action = theme === "dark" ? "Switch to light theme" : "Switch to dark theme";
  function toggle() {
    const next = currentTheme() === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    try { localStorage.setItem(STORAGE_KEY, next); } catch { /* This page can still be themed. */ }
    window.dispatchEvent(new Event(THEME_EVENT));
  }

  return (
    <Button variant={labeled ? "outline" : "ghost"} aria-label={action} title={action} onClick={toggle}
      className={labeled ? undefined : "w-11 px-0"}>
      <Sun className="brand-dark" aria-hidden />
      <Moon className="brand-light" aria-hidden />
      {labeled && <span>{action}</span>}
    </Button>
  );
}
