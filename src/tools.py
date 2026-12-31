import sqlite3


def lookup_po(conn, po_id):
    row = conn.execute(
        "SELECT * FROM purchase_orders WHERE po_id = ?",
        (po_id,)
    ).fetchone()

    if row is None:
        return None

    return dict(row)


def lookup_receipts(conn, po_id):
    rows = conn.execute(
        "SELECT * FROM receipts WHERE po_id = ?",
        (po_id,)
    ).fetchall()

    return [dict(row) for row in rows]


def search_emails(conn, vendor_id, keyword):
    pattern = f"%{keyword}%"

    rows = conn.execute(
        "SELECT * FROM emails WHERE vendor_id = ? AND (body LIKE ? OR subject LIKE ?)",
        (vendor_id, pattern, pattern),
    ).fetchall()

    return [dict(row) for row in rows]

def check_vendor_history(conn, vendor_id):
    rows = conn.execute(
        "SELECT * FROM invoices WHERE vendor_id = ? ORDER BY invoice_date",
        (vendor_id,)
    ).fetchall()

    return [dict(row) for row in rows]


if __name__ == "__main__":
    conn = sqlite3.connect("workbench.db")
    conn.row_factory = sqlite3.Row

    print(lookup_po(conn, 103))
    print(lookup_receipts(conn, 103))
    print(lookup_po(conn, 999))

    print(search_emails(conn, 1, "chair"))
    print(search_emails(conn, 3, "chair"))

    print([inv["invoice_id"] for inv in check_vendor_history(conn, 2)])

    print (search_emails(conn, 1, "partial"))
    conn.close()