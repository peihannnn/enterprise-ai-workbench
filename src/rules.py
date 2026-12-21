import sqlite3

def check_missing_po(invoice):
    if invoice["po_id"] is None:
        return "missing_po"
    return None  

def check_bank_change(invoice):
    if invoice["bank_account"] != invoice["vendor_bank"]:
        return "bank_change"
    return None

def check_calculation(invoice):
    expected_subtotal = (
        invoice["quantity"] * invoice["unit_price"]
    )

    expected_total = (
        invoice["subtotal"] + invoice["tax"]
    )

    if (
        invoice["subtotal"] != expected_subtotal
        or invoice["total"] != expected_total
    ):
        return "calculation_error"

    return None

def check_duplicate(invoice, seen):
    key = (
        invoice["vendor_id"],
        invoice["invoice_number"]
    )

    if key in seen:
        return "duplicate_invoice"

    seen.add(key)
    return None

def check_quantity(invoice):
    billed = invoice["quantity"]
    received = invoice["qty_received"]

    if received is None:
        return None

    if billed > received:
        return "quantity_mismatch"

    return None

def check_price(invoice):
    po_price = invoice["po_price"]
    invoice_price = invoice["unit_price"]
    quantity = invoice["quantity"]

    if po_price is None:
        return None

    diff_per_item = abs(invoice_price - po_price)
    dollar_diff = diff_per_item * quantity
    percent_diff = diff_per_item / po_price * 100

    if percent_diff > 2 or dollar_diff > 100:
        return "price_mismatch"

    return None

def route(labels):
    if not labels:
        return "auto_approve"

    if "bank_change" in labels:
        return "human_only"

    if (
        "calculation_error" in labels
        or "duplicate_invoice" in labels
    ):
        return "rules_hold"

    return "ai_review"

def get_labels(invoice, seen):
    labels = []

    result = check_missing_po(invoice)
    if result is not None:
        labels.append(result)

    result = check_bank_change(invoice)
    if result is not None:
        labels.append(result)

    result = check_calculation(invoice)
    if result is not None:
        labels.append(result)       

    result = check_duplicate(invoice, seen)
    if result is not None:
        labels.append(result)
    
    result = check_quantity(invoice)
    if result is not None:
        labels.append(result)

    result = check_price(invoice)
    if result is not None:
        labels.append(result)

    return labels

def load_invoices(conn):
    return conn.execute("""
        SELECT
            i.*,
            v.bank_account AS vendor_bank,
            r.qty_received,
            p.unit_price AS po_price
        FROM invoices AS i
        JOIN vendors AS v
            ON i.vendor_id = v.vendor_id
        LEFT JOIN purchase_orders AS p
            ON i.po_id = p.po_id
        LEFT JOIN (
            SELECT po_id, SUM(quantity_received) AS qty_received
            FROM receipts
            GROUP BY po_id
        ) AS r
            ON i.po_id = r.po_id
        ORDER BY i.invoice_id
    """).fetchall()

if __name__ == "__main__":
    conn = sqlite3.connect("workbench.db")
    conn.row_factory = sqlite3.Row

    invoices = load_invoices(conn)

    seen = set()

    for invoice in invoices:
        labels = get_labels(invoice, seen)
        print(
            invoice["invoice_id"],
            labels,
            route(labels)
        )

    conn.close()


