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

if __name__ == "__main__":
    invoices = [
        make_price_within(1),
        make_price_mismatch(1),
        make_missing_po(1),
    ]

    for invoice in invoices:
        labels = get_labels(invoice, set())
        print(
            invoice["invoice_number"],
            labels,
            route(labels),
        )