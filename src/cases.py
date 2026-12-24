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

if __name__ == "__main__":
    invoices = [
        make_price_and_bank(1),
        make_quantity_and_calc(1),
    ]

    for invoice in invoices:
        labels = get_labels(invoice, set())
        print(
            invoice["invoice_number"],
            labels,
            route(labels),
        )