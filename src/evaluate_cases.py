from src.cases import build_cases
from src.rules import get_labels, route

if __name__ == "__main__":
    cases = build_cases()
    seen = set()
    correct = 0

    for invoice, expected in cases:
        labels = get_labels(invoice, seen)
        actual = route(labels)

        if actual == expected:
            correct += 1
        else:
            print(f"MISMATCH {invoice['invoice_number']}: expected {expected}, got {actual}")

    print(f"{correct}/{len(cases)} correct")