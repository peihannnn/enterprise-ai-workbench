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
        invoice["subtotal"] != expected_subtotal or 
        invoice["total"] != expected_total
    ):
        return "calculation_error"

    return None

def check_duplicate(invoice,seen):
    key = (invoice["vendor_id"], invoice["invoice_number"])
    if key in seen:
        return "duplicate_invoice"
    seen.add(key)

    return None

# --- Run the rules on every invoice ---
conn = sqlite3.connect("workbench.db")
conn.row_factory = sqlite3.Row

invoices = conn.execute("""
    SELECT
        i.*,
        v.bank_account AS vendor_bank
    FROM invoices AS i
    JOIN vendors AS v
        ON i.vendor_id = v.vendor_id
    ORDER BY i.invoice_id
""").fetchall()

seen = set()

for invoice in invoices:
    print(
        invoice["invoice_id"],
        check_missing_po(invoice),
        check_bank_change(invoice),
        check_calculation(invoice),
        check_duplicate(invoice, seen)
    )

conn.close()



