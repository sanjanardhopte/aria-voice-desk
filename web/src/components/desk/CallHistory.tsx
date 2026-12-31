"use client";

import { useState } from "react";

import { Transcript } from "@/components/call/Transcript";
import { useCallHistory } from "@/hooks/useCallHistory";

function duration(seconds: number) {
  return `${Math.floor(seconds / 60)}m ${seconds % 60}s`;
}

export function CallHistory() {
  const { records, clear } = useCallHistory();
  const [selected, setSelected] = useState<string | null>(null);
  const record = records.find((item) => item.id === selected) ?? records[0];
  const card = "rounded-xl border border-stone-200 bg-white";

  if (!record) {
    return (
      <p className="mx-auto max-w-7xl p-8 text-stone-500">
        No calls yet. Finished calls will appear here.
      </p>
    );
  }

  return (
    <div className="grid gap-4 lg:grid-cols-[20rem_minmax(0,1fr)]">
      <aside className="space-y-2">
        <div className={`${card} p-3 text-sm`}>
          <h2 className="font-semibold">Manager dashboard</h2>
          <p>Calls handled: {records.length}</p>
          <p>
            Without handoff:{" "}
            {Math.round((100 * records.filter((r) => !r.handoff).length) / records.length)}%
          </p>
          <p>Need follow-up: {records.filter((r) => r.handoff).length}</p>
          <p>
            Handoff reasons:{" "}
            {[...new Set(records.flatMap((r) => r.handoff?.reason ?? []))].join(", ") || "none"}
          </p>
        </div>
        {records.map((item) => (
          <button
            key={item.id}
            onClick={() => setSelected(item.id)}
            aria-pressed={item.id === record.id}
            className={`${card} w-full p-3 text-left text-sm aria-pressed:border-violet-400`}
          >
            <span className="block font-medium">{new Date(item.startedAt).toLocaleString()}</span>
            <span className="text-stone-500">
              {item.order?.order_id ?? "No verified order"} · {duration(item.seconds)} ·{" "}
              {item.handoff ? "Handed off" : "Ended"}
            </span>
          </button>
        ))}
        <p className="text-xs text-stone-500">Last 20 calls, saved in this browser only.</p>
        <button
          onClick={() => window.confirm("Delete all saved calls?") && clear()}
          className="text-sm text-red-400 underline"
        >
          Clear history
        </button>
      </aside>

      <section className={`${card} min-w-0`}>
        <div className="border-b border-stone-200 p-4 text-sm">
          <h2 className="text-base font-semibold">
            {record.order ? `${record.order.customer} · ${record.order.item}` : "Unverified caller"}
          </h2>
          {record.handoff && <p className="text-stone-500">Handoff: {record.handoff.summary}</p>}
        </div>
        <Transcript key={record.id} lines={record.lines} active={null} />
      </section>
    </div>
  );
}
