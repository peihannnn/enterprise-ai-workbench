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


if __name__ == "__main__":
    invoice = make_clean(1)
    print(invoice)

    labels = get_labels(invoice, set())
    print(labels, route(labels))