-- Additional synthetic agent evaluation cases

-- Purchase order for case 912
INSERT INTO purchase_orders
    (po_id, vendor_id, item, quantity, unit_price, order_date, requested_by)
VALUES
    (109, 2, 'Lamp', 20, 15.00, '2026-11-23', 'James Chen');


-- Receipt for case 912
INSERT INTO receipts
    (receipt_id, po_id, quantity_received, received_date)
VALUES
    (509, 109, 20, '2026-11-25');


-- Two new invoices
INSERT INTO invoices
    (invoice_id, invoice_number, vendor_id, po_id, quantity,
     unit_price, subtotal, tax, total, bank_account, invoice_date)
VALUES
    (911, 'C-204', 3, NULL, 10, 120.00,
     1200.00, 0, 1200.00, '3333', '2026-11-26'),

    (912, 'B-105', 2, 109, 20, 17.00,
     340.00, 0, 340.00, '2222', '2026-11-26');


-- Supporting emails
INSERT INTO emails
    (email_id, vendor_id, po_id, sender, sent_date, subject, body)
VALUES
    (704, 3, NULL, 'orders@cedar-payments.example',
     '2026-11-26',
     'Desk order authorization',
     'The 10 desks were verbally approved by your purchasing department. We do not have a purchase order number.'),

    (705, 2, 109, 'procurement@workbench.example',
     '2026-11-24',
     'Approved lamp price amendment for PO 109',
     'Procurement approved the revised price of $17 per lamp for all 20 units under PO 109 before delivery. The original PO record has not yet been updated.');