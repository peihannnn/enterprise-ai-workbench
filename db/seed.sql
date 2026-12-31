-- ===== VENDORS =====
INSERT INTO vendors (vendor_id, name, email, phone, bank_account, bank_account_changed_at) VALUES
    (1, 'Acme Supplies',   'billing@acme.example',   '212-555-0101', '1111', NULL),
    (2, 'Bright Office',   'ap@brightoffice.example', '312-555-0102', '2222', NULL),
    (3, 'Cedar Furniture', 'finance@cedar.example',   '718-555-0103', '3333', NULL);

-- ==== PURCHASE ORDERS ====
INSERT INTO purchase_orders (po_id, vendor_id, item, quantity, unit_price, order_date, requested_by) VALUES
    (101, 1, 'Chair', 100, 50.00, '2026-11-01', 'Maria Lopez'),
    (102, 2, 'Lamp', 50, 15.00, '2026-11-02', 'James Chen'),
    (103, 1, 'Chair', 100, 50.00, '2026-11-05', 'Alice Johnson'),
    (104, 2, 'Lamp', 50, 15.00, '2026-11-06', 'James Chen'),
    (105, 2, 'Lamp', 50, 15.00, '2026-11-08', 'James Chen'),
    (106, 2, 'Paper box', 40, 25.00, '2026-11-10', 'Priya Shah'),
    (107, 3, 'Desk', 20, 200.00, '2026-11-12', 'Maria Lopez'),
    (108, 3, 'Chair', 30, 55.00, '2026-11-14', 'Priya Shah');

   
-- ==== RECEIPTS =====
INSERT INTO receipts (receipt_id, po_id, quantity_received, received_date) VALUES
    (501, 101, 100, '2026-11-08'),
    (502, 102, 50, '2026-11-09'),
    (503, 103, 80, '2026-11-12'),
    (504, 104, 50, '2026-11-13'),
    (505, 105, 50, '2026-11-15'),
    (506, 106, 40, '2026-11-17'),
    (507, 107, 20, '2026-11-19'),
    (508, 108, 30, '2026-11-21');



-- ==== INOVICES =====
INSERT INTO invoices (invoice_id, invoice_number, vendor_id,po_id, quantity, unit_price, subtotal, tax, total, bank_account, invoice_date) VALUES
    (901, 'A-001', 1, 101, 100, 50.00, 5000, 0, 5000, '1111', '2026-11-09'),  -- Case 1: clean
    (902, 'B-101', 2, 102, 50, 15.00, 750, 0, 750, '2222', '2026-11-10'),     -- Case 2: clean
    (903, 'A-002', 1, 103, 100, 50.00, 5000, 0, 5000, '1111', '2026-11-13'),  -- Case 3: quantity mismatch (billed 100, received 80)
    (904, 'B-102', 2, 104, 50, 15.20, 760, 0, 760, '2222', '2026-11-14'),     -- Case 4: price within tolerance (unit price 15.20 vs 15.00)
    (905, 'B-103', 2, 105, 50, 18.00, 900, 0, 900, '2222', '2026-11-16'),     -- Case 5: price above tolerance (unit price 18.00 vs 15.00)
    (906, 'A-001', 1, 101, 100, 50.00, 5000, 0, 5000, '1111', '2026-11-20'),   -- Case 6: duplicate invoice number (A-001)
    (907, 'C-201', 3, NULL,10, 120.00, 1200, 0, 1200, '3333', '2026-11-18'),   -- Case 7: missing purchase order (po_id is NULL)
    (908, 'B-104', 2, 106, 40, 25.00, 1000, 0, 1000, '9999', '2026-11-18'),    -- Case 8: bank account mismatch (invoice bank account 9999 vs vendor bank account 2222)
    (909, 'C-202', 3, 107, 20, 200.00, 4000, 0, 4400, '3333', '2026-11-20'),   -- Case 9: calculation error
    (910, 'C-203', 3, 108, 30, 55.00, 1650, 0, 1650, '3333', '2026-11-22');    -- Case 10: clean
    
INSERT INTO emails (
    email_id,
    vendor_id,
    po_id,
    sender,
    sent_date,
    subject,
    body
)
VALUES (
    701,
    1,
    103,
    'billing@acme.example',
    '2026-11-13',
    'Partial delivery of chairs',
    'We delivered 80 chairs. The remaining 20 chairs will be shipped separately.'
);

-- Case 905: vendor announced a price increase, but we never agreed to it
-- Case 907: vendor claims a verbal order, but names no requester

INSERT INTO emails (email_id, vendor_id, po_id, sender, sent_date, subject, body) VALUES
    (702, 2, 105, 'ap@brightoffice.example', '2026-11-16',
     'Updated lamp pricing for PO 105',
     'Our lamp price increased from $15 to $18 per unit this month. All 50 lamps ordered by James Chen have been delivered.'),
    (703, 3, NULL, 'finance@cedar.example', '2026-11-18',
     'Furniture order confirmation for invoice C-201',
     'We received a verbal request from your purchasing team for 10 furniture items. We have not yet received a purchase order number.');