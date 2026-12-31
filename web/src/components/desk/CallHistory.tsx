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
  const card = "rounded-xl border border-white/10 bg-white/5";

  if (!record) {
    return (
      <p className="mx-auto max-w-7xl p-8 text-slate-400">
        No calls yet. Finished calls will appear here.
      </p>
    );
  }

  return (
    <main className="mx-auto grid max-w-7xl gap-4 p-4 lg:grid-cols-[20rem_minmax(0,1fr)]">
      <aside className="space-y-2">
        {records.map((item) => (
          <button
            key={item.id}
            onClick={() => setSelected(item.id)}
            aria-pressed={item.id === record.id}
            className={`${card} w-full p-3 text-left text-sm aria-pressed:border-violet-400`}
          >
            <span className="block font-medium">{new Date(item.startedAt).toLocaleString()}</span>
            <span className="text-slate-400">
              {item.order?.order_id ?? "No verified order"} · {duration(item.seconds)} ·{" "}
              {item.handoff ? "Handed off" : "Ended"}
            </span>
          </button>
        ))}
        <p className="text-xs text-slate-500">Last 20 calls, saved in this browser only.</p>
        <button
          onClick={() => window.confirm("Delete all saved calls?") && clear()}
          className="text-sm text-red-400 underline"
        >
          Clear history
        </button>
      </aside>

      <section className={`${card} min-w-0`}>
        <div className="border-b border-white/10 p-4 text-sm">
          <h2 className="text-base font-semibold">
            {record.order ? `${record.order.customer} · ${record.order.item}` : "Unverified caller"}
          </h2>
          {record.handoff && <p className="text-slate-300">Handoff: {record.handoff.summary}</p>}
        </div>
        <Transcript key={record.id} lines={record.lines} active={null} />
      </section>
    </main>
  );
}
