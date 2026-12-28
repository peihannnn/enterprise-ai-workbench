import sqlite3

def lookup_po(conn, po_id):
    row = conn.execute(
        "SELECT * FROM purchase_orders WHERE po_id = ?",(po_id,)  
    ).fetchone()

    if row is None:
        return None 

    return dict(row)


def lookup_receipts(conn, po_id):
    rows = conn.execute(
        "SELECT * FROM receipts WHERE po_id = ?",(po_id,)  # blank 3
    ).fetchall() 

    return [dict(row) for row in rows]

def search_emails(conn, keyword):
    pattern = f"%{keyword}%"

    sql = "SELECT * FROM emails WHERE body LIKE ?"

    cursor = conn.execute(sql, (pattern,))

    rows = cursor.fetchall()

    return [dict(row) for row in rows]    

if __name__ == "__main__":
    conn = sqlite3.connect("workbench.db")
    conn.row_factory = sqlite3.Row

    print(lookup_po(conn, 103))
    print(lookup_receipts(conn, 103))
    print(lookup_po(conn, 999))
    print(search_emails(conn, "chair"))
    conn.close()