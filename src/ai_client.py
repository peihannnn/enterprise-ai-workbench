import os
from dotenv import load_dotenv
from openai import OpenAI
from src.recommendation import Recommendation

load_dotenv()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"]
)

INSTRUCTIONS = """You review vendor invoices.
Reply with ONLY valid JSON.
Use exactly these fields:
- action: approve, hold, or investigate
- reason: one short sentence

Do not include Markdown or other text.
"""

def review_invoice(invoice, labels):
    facts = (
        f"Problems: {labels}\n"
        f"Billed quantity: {invoice['quantity']}\n"
        f"Received quantity: {invoice['qty_received']}\n"
        f"Invoice price: {invoice['unit_price']}\n"
        f"PO price: {invoice['po_price']}"
    )

    response = client.chat.completions.create(
        model="openrouter/free",
        messages=[
            {"role": "system", "content": INSTRUCTIONS},
            {"role": "user", "content": facts},
        ]
    )
    text = response.choices[0].message.content
    return Recommendation.model_validate_json(text)

if __name__ == "__main__":
    from src.cases import make_quantity_mismatch
    from src.rules import get_labels

    invoice = make_quantity_mismatch(1)
    labels = get_labels(invoice, set())

    print(labels)
    print(review_invoice(invoice, labels))