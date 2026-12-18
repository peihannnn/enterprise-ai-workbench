import sqlite3

def check_missing_po(invoice):
    if invoice["po_id"] is None:
        return "missing_po"
    return None

def check_bank_change(invoice):
    if invoice["bank_account"] != invoice["vendor_bank"]:
        return "bank_change"
    return None

# --- Run the rules on every invoice ---
conn = sqlite3.connect("workbench.db")
conn.row_factory = sqlite3.Row

invoices = conn.execute("""
    SELECT i.*, v.bank_account AS vendor_bank 
    FROM invoices i 
    JOIN vendors v ON i.vendor_id = v.vendor_id
    ORDER BY i.invoice_id
""").fetchall()

for invoice in invoices:
    print (invoice["invoice_id"],
           check_missing_po(invoice),
           check_bank_change(invoice))

conn.close()
        
 
