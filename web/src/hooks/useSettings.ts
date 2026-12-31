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

const TONES = ["friendly", "formal", "empathetic"];
const VOICES = ["priya", "ritu"];
const LANGUAGES = ["auto", "english", "hindi", "hinglish"];
const REPLY_LENGTHS = ["short", "detailed"];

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

function sanitize(value: unknown): Settings {
  if (!value || typeof value !== "object" || Array.isArray(value)) {
    return DEFAULTS;
  }

  const input = value as Record<string, unknown>;
  const speed =
    typeof input.speed === "number" && Number.isFinite(input.speed)
      ? Math.min(1.3, Math.max(0.7, input.speed))
      : DEFAULTS.speed;

  return {
    speed,
    tone: TONES.includes(String(input.tone))
      ? String(input.tone)
      : DEFAULTS.tone,
    voice: VOICES.includes(String(input.voice))
      ? String(input.voice)
      : DEFAULTS.voice,
    language: LANGUAGES.includes(String(input.language))
      ? String(input.language)
      : DEFAULTS.language,
    reply_length: REPLY_LENGTHS.includes(String(input.reply_length))
      ? String(input.reply_length)
      : DEFAULTS.reply_length,
    custom_instructions:
      typeof input.custom_instructions === "string"
        ? input.custom_instructions.slice(0, 500)
        : "",
  };
}

function parse(raw: string): Settings {
  try {
    return sanitize(JSON.parse(raw || "{}"));
  } catch {
    return DEFAULTS;
  }
}

export function useSettings() {
  const raw = useSyncExternalStore(subscribe, read, () => "");
  const settings = useMemo(() => parse(raw), [raw]);

  function save(next: Settings) {
    const safe = sanitize(next);
    try {
      localStorage.setItem(KEY, JSON.stringify(safe));
    } catch {
      return;
    }
    listeners.forEach((listener) => listener());
  }

  return { settings, save };
}
