from src.rules import get_labels, route


def make_clean(n):
    quantity = 10 + n
    price = 20.00
    subtotal = quantity * price
    tax = 0

    return {
        "invoice_id": 1000 + n,
        "invoice_number": f"CL-{n}",
        "vendor_id": 1,
        "po_id": 100 + n,
        "quantity": quantity,
        "unit_price": price,
        "subtotal": subtotal,
        "tax": tax,
        "total": subtotal + tax,
        "bank_account": "1111",
        "vendor_bank": "1111",
        "qty_received": quantity,
        "po_price": price,
    }

def make_quantity_mismatch(n):
    invoice = make_clean(n)
    invoice["invoice_number"] = f"QT-{n}"
    invoice["qty_received"] = invoice["quantity"] - 1
    return invoice


# Paste the new function here
def make_price_within(n):
    invoice = make_clean(n)
    invoice["invoice_number"] = f"PW-{n}"
    invoice["po_price"] = 19.80
    return invoice


def make_price_mismatch(n):
    invoice = make_clean(n)
    invoice["invoice_number"] = f"PM-{n}"
    invoice["po_price"] = 15.00
    return invoice


def make_missing_po(n):
    invoice = make_clean(n)
    invoice["invoice_number"] = f"MP-{n}"
    invoice["po_id"] = None
    invoice["po_price"] = None
    invoice["qty_received"] = None
    return invoice

def make_calculation_error(n):
    invoice = make_clean(n)
    invoice["invoice_number"] = f"CE-{n}"
    invoice["total"] = invoice["total"] + 100
    return invoice

def make_bank_change(n):
    invoice = make_clean(n)
    invoice["invoice_number"] = f"BC-{n}"
    invoice["bank_account"] = "9999"
    return invoice

def make_duplicate(n):
    invoice = make_clean(n)
    return invoice

def make_price_and_bank(n):
    invoice = make_price_mismatch(n)
    invoice["invoice_number"] = f"PB-{n}"
    invoice["bank_account"] = "9999"
    return invoice


def make_quantity_and_calc(n):
    invoice = make_quantity_mismatch(n)
    invoice["invoice_number"] = f"QC-{n}"
    invoice["total"] = invoice["total"] + 100
    return invoice

PLAN = [
    (make_clean, 20, "auto_approve"),
    (make_duplicate, 10, "rules_hold"),
    (make_price_within, 10, "auto_approve"),
    (make_quantity_mismatch, 10, "ai_review"),
    (make_price_mismatch, 10, "ai_review"),
    (make_missing_po, 10, "ai_review"),
    (make_calculation_error, 10, "rules_hold"),
    (make_bank_change, 10, "human_only"),
    (make_price_and_bank, 5, "human_only"),
    (make_quantity_and_calc, 5, "rules_hold"),
]


def build_cases():
    cases = []

    for recipe, count, expected in PLAN:
        for n in range(1, count + 1):
            invoice = recipe(n)
            invoice["invoice_id"] = 1001 + len(cases)
            cases.append((invoice, expected))

    return cases

if __name__ == "__main__":
    cases = build_cases()
    print(len(cases))

    for invoice, expected in [cases[0], cases[20], cases[-1]]:
        print(invoice["invoice_id"], invoice["invoice_number"], expected)