import sqlite3

from src.rules import get_labels, load_invoices

if __name__ == "__main__":
    conn = sqlite3.connect("workbench.db")
    conn.row_factory = sqlite3.Row

    invoices = load_invoices(conn)
    seen = set()
    by_vendor = {}

    for invoice in invoices:
        labels = get_labels(invoice, seen)

        if not labels:
            continue

        key = invoice["vendor_id"]

        if key not in by_vendor:
            by_vendor[key] = []

        by_vendor[key].append(invoice["invoice_id"])

    print(by_vendor)
    conn.close()