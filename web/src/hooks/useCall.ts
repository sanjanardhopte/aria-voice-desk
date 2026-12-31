"use client";

import { useCallback, useRef, useState } from "react";

import type { Settings } from "./useSettings";

export type Connection = { url: string; token: string };
export type Failure = { title: string; message: string };

export function useCall() {
  const [connection, setConnection] = useState<Connection | null>(null);
  const [error, setError] = useState<Failure | null>(null);
  const [starting, setStarting] = useState(false);
  const inFlight = useRef(false);

  const fail = useCallback((title: string, message: string) => {
    // Preserve the first failure so later events do not hide its cause.
    setError((current) => current ?? { title, message });
    setConnection(null);
  }, []);

  const start = useCallback(
    async (settings: Settings) => {
      // A ref blocks duplicate requests immediately, before React re-renders.
      if (inFlight.current) return;

      inFlight.current = true;
      setError(null);
      setStarting(true);

      try {
        const response = await fetch("/api/token", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(settings),
        });

        if (!response.ok) {
          const payload = await response.json().catch(() => null);
          const message =
            typeof payload?.error === "string"
              ? payload.error
              : "Could not create the call. Please try again.";

          fail(
            response.status === 429 ? "Too many requests" : "Service error",
            message,
          );
          return;
        }

        const data = (await response.json()) as Connection;

        if (!data.url || !data.token) {
          throw new Error("Invalid token response");
        }

        setConnection(data);
      } catch {
        fail("Service error", "Could not create the call. Please try again.");
      } finally {
        inFlight.current = false;
        setStarting(false);
      }
    },
    [fail],
  );

  const end = useCallback(() => setConnection(null), []);

  return { connection, error, starting, start, end, fail };
}
