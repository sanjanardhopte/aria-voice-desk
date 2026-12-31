const SAMPLES = [
  ["ORD-101", "4321", "Out for delivery"],
  ["ORD-102", "8890", "Delivered"],
  ["ORD-103", "1177", "Processing"],
  ["ORD-104", "5602", "Delivered"],
  ["ORD-105", "7345", "Shipped"],
  ["ORD-106", "2468", "Delivered"],
];

export function SampleOrders() {
  return (
    <section className="rounded-xl border border-white/10 bg-white/5 p-4 text-sm">
      <h2 className="mb-3 text-base font-semibold">Test orders</h2>
      <table className="w-full text-left">
        <thead className="text-slate-400">
          <tr><th>Order</th><th>Phone</th><th>Original status</th></tr>
        </thead>
        <tbody>
          {SAMPLES.map(([id, digits, status]) => (
            <tr key={id}><td>{id}</td><td>{digits}</td><td>{status}</td></tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}
