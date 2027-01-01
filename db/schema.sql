-- Vendors we buy from
CREATE TABLE vendors (
    vendor_id               INTEGER PRIMARY KEY,
    name                    TEXT NOT NULL,
    email                   TEXT,     -- official contact on file
    phone                   TEXT,     -- for verifying by phone
    bank_account            TEXT,     -- the account we normally pay
    bank_account_changed_at TEXT      -- last change date (fraud signal)
);

-- What we ordered (one item per PO in this version)
CREATE TABLE purchase_orders (
    po_id         INTEGER PRIMARY KEY,
    vendor_id     INTEGER NOT NULL REFERENCES vendors(vendor_id),
    item          TEXT NOT NULL,
    quantity      INTEGER NOT NULL,
    unit_price    REAL NOT NULL,
    order_date    TEXT,
    requested_by  TEXT                -- who to ask if something's unclear
);

-- What actually arrived (a PO can have several receipts)
CREATE TABLE receipts (
    receipt_id         INTEGER PRIMARY KEY,
    po_id              INTEGER NOT NULL REFERENCES purchase_orders(po_id),
    quantity_received  INTEGER NOT NULL,
    received_date      TEXT
);

-- What the vendor is charging
CREATE TABLE invoices (
    invoice_id      INTEGER PRIMARY KEY,
    invoice_number  TEXT NOT NULL,    -- vendor's own number (catches duplicates)
    vendor_id       INTEGER NOT NULL REFERENCES vendors(vendor_id),
    po_id           INTEGER REFERENCES purchase_orders(po_id),  -- empty = missing PO
    quantity        INTEGER,
    unit_price      REAL,
    subtotal        REAL,
    tax             REAL,
    total           REAL,             -- recompute to catch calculation errors
    bank_account    TEXT,             -- compare with vendor's account on file
    invoice_date    TEXT
);

-- Messages the AI agent can search
CREATE TABLE emails (
    email_id    INTEGER PRIMARY KEY,
    vendor_id   INTEGER REFERENCES vendors(vendor_id),
    po_id       INTEGER REFERENCES purchase_orders(po_id),
    sender      TEXT,
    sent_date   TEXT,
    subject     TEXT,
    body        TEXT
);

CREATE TABLE agent_runs (
    run_id        INTEGER PRIMARY KEY,
    invoice_id    INTEGER NOT NULL REFERENCES invoices(invoice_id),  -- blank 1
    run_at        TEXT DEFAULT CURRENT_TIMESTAMP,   -- filled in automatically (UTC time)
    findings      TEXT,
    ai_action     TEXT NOT NULL,     -- what the AI said
    reason        TEXT,
    problems      TEXT,              -- guardrails that fired
    final_action        TEXT NOT NULL      -- blank 2: what we do after guardrails
);