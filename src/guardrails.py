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

if __name__ == "__main__":
    from src.cases import make_bank_change, make_price_mismatch, make_quantity_mismatch

    short = make_quantity_mismatch(1)

    print(check_guardrails("approve", short, ["quantity_mismatch"]))
    print(check_guardrails("hold", short, ["quantity_mismatch"]))
    print(check_guardrails("approve", make_bank_change(1), ["bank_change"]))
    print(check_guardrails("approve", make_price_mismatch(1), ["price_mismatch"]))

    large = make_price_mismatch(1)
    large["total"] = APPROVE_LIMIT + 1

    print(check_guardrails("approve", large, ["price_mismatch"]))

    price = make_price_mismatch(1)
    our_email = [{"sender": "procurement@workbench.example"}]
    print(check_guardrails("approve", price, ["price_mismatch"], our_email))

    print(final_action("approve", ["price_not_approved"]))
    print(final_action("approve", []))
    print(final_action("hold", []))