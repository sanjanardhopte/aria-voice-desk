"use client";

import { useEffect, useRef } from "react";

import type { Line } from "@/lib/types";

type Props = { lines: Line[]; active: Line["speaker"] | null };

function group(lines: Line[]) {
  return [...lines]
    .sort((a, b) => a.at - b.at)
    .reduce<Line[]>((groups, line) => {
      const last = groups.at(-1);
      if (last?.speaker !== line.speaker) return [...groups, line];
      return [...groups.slice(0, -1), { ...last, text: `${last.text} ${line.text}` }];
    }, []);
}

export function Transcript({ lines, active }: Props) {
  const box = useRef<HTMLOListElement>(null);
  const follow = useRef(true);
  const entries = group(lines);

  useEffect(() => {
    const element = box.current;
    if (element && follow.current) {
      element.scrollTo({ top: element.scrollHeight, behavior: "smooth" });
    }
  }, [lines]);

  return (
    <ol
      ref={box}
      aria-label="Call transcript"
      onScroll={({ currentTarget: element }) => {
        follow.current =
          element.scrollHeight - element.scrollTop - element.clientHeight < 80;
      }}
      className="h-[min(58vh,38rem)] min-h-72 space-y-5 overflow-y-auto p-4 sm:p-6"
    >
      {!entries.length && (
        <li className="flex min-h-48 items-center justify-center text-center text-sm text-stone-400">
          Your conversation with Aria will appear here.
        </li>
      )}

      {entries.map((line, index) => {
        const live = index === entries.length - 1 && line.speaker === active;
        const aria = line.speaker === "aria";

        return (
          <li
            key={line.id}
            className={`grid grid-cols-[5rem_minmax(0,1fr)] gap-3 sm:grid-cols-[6rem_minmax(0,1fr)] ${
              aria ? "" : "pl-2 sm:pl-8"
            }`}
          >
            <div className="pt-2">
              <p className="text-sm font-semibold text-stone-700">
                {aria ? "Aria" : "Customer"}
              </p>
              <p className="mt-1 text-xs tabular-nums text-stone-400">
                {new Date(line.at).toLocaleTimeString([], {
                  hour: "2-digit",
                  minute: "2-digit",
                  second: "2-digit",
                })}
              </p>
            </div>

            <p
              aria-live={live ? "polite" : undefined}
              className={`break-words rounded-2xl border px-4 py-3 text-sm leading-7 ${
                live
                  ? "border-teal-700/40 bg-teal-50 font-semibold text-stone-900"
                  : aria
                    ? "border-stone-200 bg-white text-stone-700"
                    : "border-stone-200 bg-[#f7f6f2] text-stone-700"
              }`}
            >
              {line.text}
              {live && (
                <span className="ml-2 inline-block size-1.5 rounded-full bg-teal-700 align-middle" />
              )}
            </p>
          </li>
        );
      })}
    </ol>
  );
}
