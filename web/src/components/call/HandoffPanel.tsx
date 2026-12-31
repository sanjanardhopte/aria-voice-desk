"use client";

import { Headset } from "lucide-react";
import { useEffect, useRef } from "react";

import type { Handoff } from "@/lib/types";

export function HandoffPanel({ handoff }: { handoff: Handoff }) {
  const panel = useRef<HTMLDivElement>(null);
  const details = [
    ["Customer", handoff.customer ?? "Not verified"],
    ["Order", handoff.order_id ?? "Not shared"],
    ["Reason", handoff.reason.replaceAll("_", " ")],
    ["Summary", handoff.summary],
  ];

  useEffect(() => panel.current?.focus(), []);

  return (
    <div ref={panel} tabIndex={-1} role="alert" className="space-y-4 rounded-xl border border-violet-400 bg-violet-500/10 p-6">
      <Headset className="size-8 text-violet-300" aria-hidden />
      <h2 className="text-xl font-semibold">Connecting you to a human support team</h2>
      <p className="text-slate-300">Please stay with us while we prepare your support handoff.</p>
      <div className="h-2 overflow-hidden rounded bg-white/10">
        <div className="h-full w-2/3 animate-pulse rounded bg-violet-400 motion-reduce:animate-none" />
      </div>
      <p className="text-sm text-slate-400">(Human support integration required — simulated handoff)</p>
      <dl className="grid grid-cols-[6rem_1fr] gap-2 text-sm">
        {details.map(([label, value]) => (
          <div key={label} className="contents">
            <dt className="text-slate-400">{label}</dt>
            <dd>{value}</dd>
          </div>
        ))}
      </dl>
    </div>
  );
}
