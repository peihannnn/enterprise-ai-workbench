from src.rules import check_calculation, check_missing_po, check_bank_change, check_price, check_quantity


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

def test_check_price_flags_price_above_tolerance():
    invoice = {
        "po_price": 15.00,
        "unit_price": 18.00,
        "quantity": 50
    }

    assert check_price(invoice) == "price_mismatch"

def test_check_price_within_tolerance_passes():
    invoice = {
        "po_price": 15.00,
        "unit_price": 15.20,
        "quantity": 50
    }

    assert check_price(invoice) is None

def test_check_price_flags_price_undercharge():
    invoice = {
        "po_price": 20.00,
        "unit_price": 10.00,
        "quantity": 10
    }

    assert check_price(invoice) == "price_mismatch"

def test_check_price_skips_when_po_price_is_missing():
    invoice = {
        "po_price": None,
        "unit_price": 15.00,
        "quantity": 50
    }

    assert check_price(invoice) is None

def test_check_calculation_flags_subtotal_mismatch():
    invoice = {
        "quantity": 20,
        "unit_price": 200.00,
        "subtotal": 4500.00,
        "tax": 0.00,
        "total": 4400.00
    }

    assert check_calculation(invoice) == "calculation_error"

def test_check_calculation_flags_total_mismatch():
    invoice = {
        "quantity": 20,
        "unit_price": 200.00,
        "subtotal": 4500.00,
        "tax": 000.00,
        "total": 4500.00
    }

    assert check_calculation(invoice) == "calculation_error"

def test_check_calculation_passes_when_totals_match():
    invoice = {
        "quantity": 20,
        "unit_price": 200.00,
        "subtotal": 4000.00,
        "tax": 0.00,
        "total": 4000.00
    }

    assert check_calculation(invoice) is None   