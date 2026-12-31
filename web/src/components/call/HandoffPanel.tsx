"use client";

import { Headset, ShieldCheck } from "lucide-react";
import { useEffect, useRef } from "react";

import type { Handoff } from "@/lib/types";

const REASONS: Record<string, string> = {
  damaged_item: "Damaged or defective item",
  customer_request: "Customer requested human support",
  not_covered: "Request needs policy review",
  verification_failed: "Order verification could not be completed",
  return_request: "Return request needs human review",
};

export function HandoffPanel({ handoff }: { handoff: Handoff }) {
  const panel = useRef<HTMLElement>(null);

  useEffect(() => {
    panel.current?.focus();
  }, []);

  const details = [
    ["Customer", handoff.customer ?? "Not verified"],
    ["Order", handoff.order_id ?? "Not verified"],
    ["Reason", REASONS[handoff.reason] ?? handoff.reason.replaceAll("_", " ")],
    ["Summary", handoff.summary],
  ];

  return (
    <section
      ref={panel}
      tabIndex={-1}
      aria-labelledby="handoff-title"
      className="space-y-5 rounded-2xl border border-amber-200 bg-amber-50 p-5 text-stone-800 shadow-sm outline-none sm:p-6"
    >
      <div className="flex items-start gap-3">
        <div className="rounded-xl bg-white p-3 text-amber-800 ring-1 ring-amber-200">
          <Headset className="size-6" aria-hidden />
        </div>
        <div className="min-w-0">
          <p className="text-xs font-semibold uppercase tracking-[0.16em] text-amber-800">
            Support escalation
          </p>
          <h2 id="handoff-title" className="mt-1 text-xl font-semibold tracking-tight">
            Your request has been prepared for human support
          </h2>
          <p className="mt-1 text-sm leading-6 text-stone-600">
            Aria has stopped listening so you will not accidentally trigger another
            order action during this handoff.
          </p>
        </div>
      </div>

      <div className="rounded-xl border border-amber-200 bg-white p-4">
        <div className="flex items-center gap-2 text-sm font-semibold text-stone-800">
          <ShieldCheck className="size-4 text-amber-700" aria-hidden />
          Case prepared · awaiting human-support integration
        </div>
        <div className="mt-3 h-1.5 overflow-hidden rounded-full bg-stone-100">
          <div className="flex items-center gap-2 text-xs font-medium text-amber-800">
            <span className="size-2 rounded-full bg-amber-600" aria-hidden />
            Awaiting human-support integration
          </div>
        </div>
        <p className="mt-2 text-xs leading-5 text-stone-500">
          This case has been prepared, but it has not been sent to a staffed support
          queue. No live agent has joined. A support-queue integration is still required.
        </p>
      </div>

      <dl className="grid gap-x-5 gap-y-4 sm:grid-cols-[7rem_1fr]">
        {details.map(([label, value]) => (
          <div key={label} className="contents">
            <dt className="text-sm font-medium text-stone-500">{label}</dt>
            <dd className="min-w-0 break-words text-sm leading-6 text-stone-800">
              {value}
            </dd>
          </div>
        ))}
      </dl>

      <p className="text-xs text-stone-500">
        {handoff.customer_verified
          ? "Customer and order details were verified during this call."
          : "No verified customer or order details are attached to this handoff."}
      </p>
    </section>
  );
}
