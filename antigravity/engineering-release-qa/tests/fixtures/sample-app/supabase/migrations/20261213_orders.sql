CREATE TABLE public.orders (id uuid primary key, total numeric);
ALTER TABLE public.orders ADD COLUMN tenant_id uuid NOT NULL;
ALTER TABLE public.orders DROP COLUMN legacy_code;
