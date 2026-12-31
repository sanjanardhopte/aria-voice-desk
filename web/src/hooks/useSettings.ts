"use client";

import { useMemo, useSyncExternalStore } from "react";

export const DEFAULTS = {
  speed: 1,
  tone: "friendly",
  voice: "priya",
  language: "auto",
  reply_length: "short",
  custom_instructions: "",
};

export type Settings = typeof DEFAULTS;

const KEY = "aria.settings";
const listeners = new Set<() => void>();

function subscribe(listener: () => void) {
  listeners.add(listener);
  return () => void listeners.delete(listener);
}

function read() {
  try {
    return localStorage.getItem(KEY) ?? "";
  } catch {
    return "";
  }
}

function parse(raw: string): Settings {
  try {
    return { ...DEFAULTS, ...JSON.parse(raw || "{}") };
  } catch {
    return DEFAULTS;
  }
}

export function useSettings() {
  const raw = useSyncExternalStore(subscribe, read, () => "");
  const settings = useMemo(() => parse(raw), [raw]);

  function save(next: Settings) {
    try {
      localStorage.setItem(KEY, JSON.stringify(next));
    } catch {
      return;
    }
    listeners.forEach((listener) => listener());
  }

  return { settings, save };
}
