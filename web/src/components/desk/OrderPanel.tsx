import type { OrderInfo } from "@/lib/types";

function statusStyle(status: string) {
  const value = status.toLowerCase();

  if (value.includes("delivered")) {
    return "border-emerald-300 bg-emerald-100 text-emerald-950";
  }

  if (value.includes("out for delivery")) {
    return "border-amber-300 bg-amber-100 text-amber-950";
  }

  if (value.includes("processing")) {
    return "border-sky-300 bg-sky-100 text-sky-950";
  }

  return "border-slate-300 bg-slate-100 text-slate-950";
}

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
    <section className="rounded-xl border border-stone-200 bg-white p-4 shadow-sm">
      <h2 className="mb-3 font-semibold text-stone-900">Call information</h2>
      {rows ? (
        <dl className="grid grid-cols-[5rem_1fr] gap-2 text-sm">
          {rows.map(([label, value]) => (
            <div key={label} className="contents">
              <dt className="text-stone-500">{label}</dt>
              <dd className="min-w-0 break-words text-stone-800">
                {label === "Status" ? (
                  <span
                    className={`inline-flex rounded-full border px-2.5 py-1 text-xs font-semibold leading-5 ${statusStyle(value)}`}
                  >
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
        <p className="text-sm text-stone-500">
          Customer details will appear after order verification.
        </p>
      )}
    </section>
  );
}
