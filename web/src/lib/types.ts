export type Line = { id: string; speaker: "customer" | "aria" | "system"; text: string; at: number };

export type OrderInfo = {
  order_id: string;
  customer: string;
  customer_verified?: boolean;
  item: string;
  value_in_rupees: number;
  payment: string;
  status: string;
  courier: string | null;
  expected_delivery: string | null;
};

export type Handoff = {
  reason: string;
  summary: string;
  customer: string | null;
  order_id: string | null;
  customer_verified: boolean;
};
