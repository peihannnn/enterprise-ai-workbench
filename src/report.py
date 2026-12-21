import sqlite3

from src.rules import get_labels, load_invoices

if __name__ == "__main__":
    conn = sqlite3.connect("workbench.db")
    conn.row_factory = sqlite3.Row

    invoices = load_invoices(conn)
    seen = set()

    by_vendor = {}
    all_labels = []

    for invoice in invoices:
        labels = get_labels(invoice, seen)

        if not labels:
            continue

        all_labels.extend(labels)

        vendor_id = invoice["vendor_id"]

        if vendor_id not in by_vendor:
            by_vendor[vendor_id] = []

        by_vendor[vendor_id].append(invoice["invoice_id"])

    print("Exceptions by vendor:")
    print(by_vendor)

    counts = {}
    for label in all_labels:
        counts[label] = counts.get(label, 0) + 1

    ranked = sorted(counts, key=counts.get, reverse=True)

    print("Exceptions by type:")

    for label in ranked:
        print(label, counts.get(label))

    conn.close()

        