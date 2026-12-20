from src.rules import check_missing_po, check_bank_change, check_quantity


def test_missing_po_flags_invoice_without_po():
    invoice = {"po_id": None}
    assert check_missing_po(invoice) == "missing_po"


def test_missing_po_passes_invoice_with_po():
    invoice = {"po_id": 101}
    assert check_missing_po(invoice) is None


def test_bank_change_flags_vendor_account_change():
    invoice = {"bank_account": "9999", "vendor_bank": "2222"}
    assert check_bank_change(invoice) == "bank_change"

def test_bank_change_passes_invoice_with_matching_bank():
    invoice = {"bank_account": "2222", "vendor_bank": "2222"}
    assert check_bank_change(invoice) is None

def test_quantity_flags_billed_more_than_received():
    invoice = {
        "quantity":100,
        "qty_received": 80
    }

    assert check_quantity(invoice) == "quantity_mismatch"

def test_quantity_passes_when_quantity_matches_received():
    invoice = {
        "quantity": 100,
        "qty_received": 100
    }

    assert check_quantity(invoice) is None

def test_quantity_skips_when_received_is_missing():
    invoice = {
        "quantity": 100,
        "qty_received": None
    }

    assert check_quantity(invoice) is None