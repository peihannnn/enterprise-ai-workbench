APPROVE_LIMIT = 1500

INTERNAL_DOMAIN = "@workbench.example"


def has_internal_email(emails):
    for email in emails:
        if email["sender"].endswith(INTERNAL_DOMAIN):
            return True
    return False

def check_guardrails(action, invoice, labels, emails=()):
    problems = []

    if action != "approve":
        return problems

    if "bank_change" in labels:
        problems.append("bank_change")

    if invoice["total"] > APPROVE_LIMIT:
        problems.append("over_limit")

    received = invoice["qty_received"]

    if received is None or invoice["quantity"] > received:
        problems.append("not_fully_received")

    if "price_mismatch" in labels and not has_internal_email(emails):
        problems.append("price_not_approved")

    return problems

def final_action(action, problems):
    if problems:
        return "investigate"
    return action

def apply_guardrails(conn, action, invoice, labels):
    emails = conn.execute(
        "SELECT * FROM emails WHERE po_id = ?",
        (invoice["po_id"],)
    ).fetchall()

    problems = check_guardrails(action, invoice, labels, emails)

    return final_action(action, problems), problems

if __name__ == "__main__":
    import sqlite3
    from src.rules import get_labels, load_invoices, route

    conn = sqlite3.connect("agent-eval.db")
    conn.row_factory = sqlite3.Row
    seen = set()

    # Pretend the AI wrongly approves everything.
    for invoice in load_invoices(conn):
        labels = get_labels(invoice, seen)
        if route(labels) == "ai_review":
            print(invoice["invoice_id"], apply_guardrails(conn, "approve", invoice, labels))

    conn.close()
