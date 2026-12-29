create table public.orders (
  id text primary key,
  customer text not null,
  phone_last4 text not null,
  item text not null,
  value integer not null,
  payment text not null,
  status text not null,
  courier text,
  tracking_id text,
  ordered_at timestamptz,
  delivered_at timestamptz,
  expected_delivery text
);

alter table public.orders enable row level security;
grant select, insert, update, delete on public.orders to service_role;