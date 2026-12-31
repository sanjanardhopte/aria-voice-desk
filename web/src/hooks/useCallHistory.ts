"use client";

import { useEffect, useMemo, useRef, useSyncExternalStore } from "react";

import type { Handoff, Line, OrderInfo } from "@/lib/types";

export type CallRecord = {
  id: string;
  startedAt: number;
  seconds: number;
  lines: Line[];
  order: OrderInfo | null;
  handoff: Handoff | null;
};

type Draft = Pick<CallRecord, "lines" | "order" | "handoff">;

const KEY = "aria.calls";
const LIMIT = 20;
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

function parse(raw: string): CallRecord[] {
  try {
    const value = JSON.parse(raw || "[]");
    return Array.isArray(value) ? value : [];
  } catch {
    return [];
  }
}

function write(records: CallRecord[]) {
  try {
    localStorage.setItem(KEY, JSON.stringify(records));
  } catch {
    return;
  }
  listeners.forEach((listener) => listener());
}

export function useCallHistory() {
  const raw = useSyncExternalStore(subscribe, read, () => "");
  const records = useMemo(() => parse(raw), [raw]);
  return { records, clear: () => write([]) };
}

export function useRecordCall(live: boolean, draft: Draft) {
  const latest = useRef(draft);

  useEffect(() => {
    latest.current = draft;
  });

  useEffect(() => {
    if (!live) return;
    const startedAt = Date.now();
    // the cleanup runs once, when the call ends for any reason
    return () => {
      const { lines, order, handoff } = latest.current;
      if (!lines.length) return;
      const seconds = Math.round((Date.now() - startedAt) / 1000);
      const record = { id: crypto.randomUUID(), startedAt, seconds, lines, order, handoff };
      write([record, ...parse(read())].slice(0, LIMIT));
    };
  }, [live]);
}
