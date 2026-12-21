import sqlite3

from src.rules import get_labels, load_invoices, route

# Correct route for each invoice, decided from the story (ground truth),
# not copied from the program's output.
EXPECTED_ROUTES = {
    901: "auto_approve",
    902: "auto_approve",
    903: "ai_review",
    904: "auto_approve",
    905: "ai_review",
    906: "rules_hold",
    907: "ai_review",
    908: "human_only",
    909: "rules_hold",
    910: "auto_approve",
}

if __name__ == "__main__":
    conn = sqlite3.connect("workbench.db")
    conn.row_factory = sqlite3.Row

    invoices = load_invoices(conn)
    seen = set()
    correct = 0

    for invoice in invoices:
        invoice_id = invoice["invoice_id"]
        actual = route(get_labels(invoice, seen))
        expected = EXPECTED_ROUTES[invoice_id]

        if actual == expected:
            correct += 1
        else:
            print(f"MISMATCH {invoice_id}: expected {expected}, got {actual}")

    print(f"{correct}/{len(invoices)} correct")

    conn.close()
