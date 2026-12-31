import type { OrderInfo } from "@/lib/types";

export function OrderPanel({ order }: { order: OrderInfo | null }) {
  const rows = order && [
    ["Customer", order.customer],
    ["Order", order.order_id],
    ["Status", order.status],
    ["Product", order.item],
    ["Payment", `₹${order.value_in_rupees} ${order.payment}`],
    ["Delivery", order.expected_delivery ?? order.courier ?? "—"],
  ];

  return (
    <section className="rounded-xl border border-white/10 bg-white/5 p-4">
      <h2 className="mb-3 font-semibold">Call information</h2>
      {rows ? (
        <dl className="grid grid-cols-[5rem_1fr] gap-2 text-sm">
          {rows.map(([label, value]) => (
            <div key={label} className="contents">
              <dt className="text-slate-400">{label}</dt>
              <dd>
                {label === "Status" ? (
                  <span className="rounded-full bg-violet-500/20 px-2 py-0.5 text-violet-200">
                    {value}
                  </span>
                ) : (
                  value
                )}
              </dd>
            </div>
          ))}
        </dl>
      ) : (
        <p className="text-sm text-slate-400">
          Customer details will appear after order verification.
        </p>
      )}
    </section>
  );
}
