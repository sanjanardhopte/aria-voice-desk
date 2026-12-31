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
    if (element && follow.current) element.scrollTop = element.scrollHeight;
  }, [lines]);

  return (
    <ol
      ref={box}
      onScroll={({ currentTarget: el }) => {
        follow.current = el.scrollHeight - el.scrollTop - el.clientHeight < 80;
      }}
      className="h-[55vh] space-y-4 overflow-y-auto p-4"
    >
      {!entries.length && <li className="text-slate-400">The conversation will appear here.</li>}
      {entries.map((line, index) => {
        const live = index === entries.length - 1 && line.speaker === active;
        const tone = line.speaker === "aria" ? "bg-violet-500/10" : "bg-sky-500/10";
        return (
          <li key={line.id} className="grid grid-cols-[5.5rem_1fr] gap-3">
            <div className="pt-2">
              <p className="text-sm font-medium">{line.speaker === "aria" ? "Aria" : "Customer"}</p>
              <p className="text-xs text-slate-500">{new Date(line.at).toLocaleTimeString()}</p>
            </div>
            <p
              className={`rounded-lg border px-4 py-3 break-words ${tone} ${
                live ? "border-violet-400 font-semibold text-white" : "border-white/10 text-slate-300"
              }`}
            >
              {line.text}
            </p>
          </li>
        );
      })}
    </ol>
  );
}
