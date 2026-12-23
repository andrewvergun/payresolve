CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS merchants (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    country CHAR(2) NOT NULL
);

CREATE TABLE IF NOT EXISTS transactions (
    id TEXT PRIMARY KEY,
    merchant_id TEXT NOT NULL REFERENCES merchants(id),
    order_id TEXT NOT NULL,
    amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
    currency CHAR(3) NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('succeeded', 'failed', 'refunded')),
    decline_code TEXT,
    created_at TIMESTAMPTZ NOT NULL 
);

CREATE INDEX IF NOT EXISTS idx_transactions_merchant_order
    ON transactions (merchant_id, order_id);

CREATE TABLE IF NOT EXISTS payouts (
    id TEXT PRIMARY KEY,
    merchant_id TEXT NOT NULL REFERENCES merchants(id),
    amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
    currency CHAR(3) NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('pending', 'in_transit', 'paid')),
    created_at TIMESTAMPTZ NOT NULL,
    arrives_on DATE NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_payouts_merchant_created
    ON payouts (merchant_id, created_at);