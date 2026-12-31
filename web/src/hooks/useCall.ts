"use client";

import { useCallback, useState } from "react";

import type { Settings } from "./useSettings";

export type Connection = { url: string; token: string };
export type Failure = { title: string; message: string };

export function useCall() {
  const [connection, setConnection] = useState<Connection | null>(null);
  const [error, setError] = useState<Failure | null>(null);
  const [starting, setStarting] = useState(false);

  const fail = useCallback((title: string, message: string) => {
    // the first failure is the real cause, so later ones do not replace it
    setError((current) => current ?? { title, message });
    setConnection(null);
  }, []);

  const start = useCallback(
    async (settings: Settings) => {
      setError(null);
      setStarting(true);
      try {
        const response = await fetch("/api/token", {
          method: "POST",
          body: JSON.stringify(settings),
        });
        if (!response.ok) throw new Error("token request failed");
        setConnection(await response.json());
      } catch {
        fail("Service error", "Could not create the call. Please try again.");
      } finally {
        setStarting(false);
      }
    },
    [fail],
  );

  const end = useCallback(() => setConnection(null), []);

  return { connection, error, starting, start, end, fail };
}
