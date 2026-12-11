
-- Enable foreign key enforcement
PRAGMA foreign_keys = ON;

-- =================================
-- 1. CUSTOMERS TABLE
-- =================================

CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    full_name TEXT NOT NULL,

    email TEXT NOT NULL UNIQUE,

    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);


-- =================================
-- 2. RECIPIENTS TABLE
-- =================================

CREATE TABLE IF NOT EXISTS recipients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    customer_id INTEGER NOT NULL,

    full_name TEXT NOT NULL,

    phone TEXT NOT NULL,

    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (customer_id)
        REFERENCES customers(id)
        ON DELETE CASCADE,

    -- Supports the composite foreign key in transfers
    UNIQUE (id, customer_id)
);


-- =================================
-- 3. TRANSFERS TABLE
-- =================================

CREATE TABLE IF NOT EXISTS transfers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    customer_id INTEGER NOT NULL,

    recipient_id INTEGER NOT NULL,

    amount_cents INTEGER NOT NULL
        CHECK (amount_cents BETWEEN 1000 AND 100000),

    fee_cents INTEGER NOT NULL
        CHECK (fee_cents >= 0),

    total_cents INTEGER NOT NULL
        CHECK (total_cents = amount_cents + fee_cents),

    status TEXT NOT NULL DEFAULT 'PENDING'
        CHECK (
            status IN (
                'PENDING',
                'PAID',
                'FAILED',
                'CANCELLED'
            )
        ),

    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (customer_id)
        REFERENCES customers(id),

    FOREIGN KEY (recipient_id, customer_id)
        REFERENCES recipients(id, customer_id)
);

-- Indexes to improve common query performance
CREATE INDEX IF NOT EXISTS idx_transfers_status_created
ON transfers(status, created_at);

CREATE INDEX IF NOT EXISTS idx_transfers_customer_created
ON transfers(customer_id, created_at);