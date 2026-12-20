from src.rules import (
    check_calculation, 
    check_missing_po, 
    check_bank_change, 
    check_price, 
    check_quantity, 
    check_duplicate,
    route
)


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

def test_calculation_flags_subtotal_mismatch():
    invoice = {
        "quantity": 20,
        "unit_price": 200,
        "subtotal": 4500,
        "tax": 0,
        "total": 4500
    }

    assert check_calculation(invoice) == "calculation_error"


def test_calculation_flags_total_mismatch():
    invoice = {
        "quantity": 20,
        "unit_price": 200,
        "subtotal": 4000,
        "tax": 400,
        "total": 4500
    }

    assert check_calculation(invoice) == "calculation_error"

def test_calculation_passes_when_everything_matches():
    invoice = {
        "quantity": 20,
        "unit_price": 200,
        "subtotal": 4000,
        "tax": 400,
        "total": 4400
    }

    assert check_calculation(invoice) is None


def test_check_duplicate_passes_same_number_different_vendor():
    seen = set()

    invoice1 = {
        "vendor_id": 101,
        "invoice_number": "A-001"
    }

    invoice2 = {
        "vendor_id": 102,
        "invoice_number": "A-001"
    }

    assert check_duplicate(invoice1, seen) is None
    assert check_duplicate(invoice2, seen) is None


def test_check_duplicate_flags_same_invoice_twice():
    seen = set()

    invoice = {
        "vendor_id": 1,
        "invoice_number": "A-001"
    }

    assert check_duplicate(invoice, seen) is None
    assert check_duplicate(invoice, seen) == "duplicate_invoice"

def test_route_approves_clean_invoice():
    assert route([]) == "auto_approve"

def test_route_sends_bank_change_to_human():
    labels = ["bank_change"]
    assert route(labels) == "human_only"

def test_route_flags_duplicate_invoice():
    labels = ["duplicate_invoice"]
    assert route(labels) == "rules_hold"

def test_route_flags_price_mismatch():
    labels = ["price_mismatch"]
    assert route(labels) == "ai_review"

def test_route_bank_change_wins_over_price_mismatch():
    labels = ["price_mismatch", "bank_change"]
    assert route(labels) == "human_only"