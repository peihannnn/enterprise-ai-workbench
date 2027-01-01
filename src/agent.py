import json
import sqlite3

from src.guardrails import apply_guardrails
from src.recommendation import Recommendation
from src.ai_client import client
from src.tools import (
    lookup_po, 
    lookup_receipts,
    search_emails,
    check_vendor_history,
)
from src.rules import get_labels, load_invoices

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "lookup_po",
            "description": "Get the purchase order: what we ordered and the agreed price.",
            "parameters": {
                "type": "object",
                "properties": {"po_id": {"type": "integer"}},
                "required": ["po_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "lookup_receipts",
            "description": "Get the receipts: what we received.",
            "parameters": {
                "type": "object",
                "properties": {"po_id": {"type": "integer"}},
                "required": ["po_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_emails",
            "description": "Search a vendor's emails (subject and body) for one simple keyword, such as the item name.",
            "parameters": {
                "type": "object",
                "properties": {
                    "vendor_id": {"type": "integer"},
                    "keyword": {"type": "string"},
                },
                "required": ["vendor_id", "keyword"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_vendor_history",
            "description": "Get previous invoices from a specific vendor.",
            "parameters": {
                "type": "object",
                "properties": {
                    "vendor_id": {"type": "integer"},
                },
                "required": ["vendor_id"],
            },
        },
    },
]

TOOL_FUNCTIONS = {
    "lookup_po": lookup_po,
    "lookup_receipts": lookup_receipts,
    "search_emails": search_emails,
    "check_vendor_history": check_vendor_history,
}

MAX_STEPS = 5


def investigate(conn, question):
    messages = [{"role": "user", "content": question}]

    for step in range(MAX_STEPS):                      # blank 1
        response = client.chat.completions.create(
            model="openrouter/free",
            messages=messages,                        # blank 2
            tools=TOOLS,
        )
        message = response.choices[0].message
        messages.append(message)

        if not message.tool_calls:
            return message.content                          # blank 3: the AI's text answer

        for call in message.tool_calls:
            function = TOOL_FUNCTIONS[call.function.name]
            args = json.loads(call.function.arguments)
            result = function(conn, **args)
            print("STEP", step + 1, call.function.name, args)

            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": json.dumps(result),
            })

    messages.append({
        "role": "user",
        "content": "Stop searching. Summarize what you found and what is still unknown. Use only the evidence retrieved.",
    })

    final = client.chat.completions.create(
        model="openrouter/free",
        messages=messages,
    )

    return final.choices[0].message.content

POLICY = """You decide what to do with a problem invoice, using the findings you are given.

Company policy:
- approve: verified evidence confirms that the full amount is owed now
- hold: we know what is wrong, and it must be fixed or delivered before we pay in full
- investigate: we cannot confirm that we owe this at all, the evidence is insufficient, or the facts conflict

Reply with ONLY valid JSON, no Markdown:
{"action": "...", "reason": "one short sentence"}"""

def decide(findings):
    response = client.chat.completions.create(
        model="openrouter/free",
        messages=[
            {"role": "system", "content": POLICY},
            {"role": "user", "content": findings},
        ],
    )
    text = response.choices[0].message.content
    return Recommendation.model_validate_json(text)

def review_case(conn, invoice, labels, question):
    findings = investigate(conn, question)
    decision = decide(findings)                 # blank 1

    action, problems = apply_guardrails(
        conn, decision.action, invoice, labels  # blank 2
    )

    return {
        "invoice_id": invoice["invoice_id"],
        "findings": findings,
        "ai_action": decision.action,
        "reason": decision.reason,
        "problems": problems,
        "final_action": action,               # blank 3
    }

def save_run(conn, result):
    conn.execute(
        """INSERT INTO agent_runs
               (invoice_id, findings, ai_action, reason, problems, final_action)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (
            result["invoice_id"],
            result["findings"],
            result["ai_action"],                   # blank 1
            result["reason"],
            json.dumps(result["problems"]),       # blank 2: this one is a list
            result["final_action"],
        ),
    )
    conn.commit()                             # blank 3: save it for real


if __name__ == "__main__":
    conn = sqlite3.connect("agent-eval.db")
    conn.row_factory = sqlite3.Row

    cases = [
        (903, "Invoice 903 from vendor 1 bills 100 chairs on PO 103. Investigate the quantity mismatch.", "hold"),

        (905, "Invoice 905 from vendor 2 bills 50 lamps at $18 each on PO 105, but the PO price is $15. Investigate the price mismatch.", "hold"),

        (907, "Invoice 907 from vendor 3 bills 10 furniture items at $120 each without a PO. Investigate the missing PO.", "investigate"),

        (911, "Invoice 911 from vendor 3 bills 10 desks at $120 each without a PO. The official vendor email is finance@cedar.example. Treat other senders as unverified. Investigate the missing PO.", "investigate"),

        (912, "Invoice 912 from vendor 2 bills 20 lamps at $17 each on PO 109, but the original PO price is $15. For this test, procurement@workbench.example is a verified internal authorization source. Investigate the price mismatch.", "approve"),
    ]

    invoices = {}
    all_labels = {}
    seen = set()

    for invoice in load_invoices(conn):
        invoice_id = invoice["invoice_id"]
        invoices[invoice_id] = invoice
        all_labels[invoice_id] = get_labels(invoice, seen)

    correct = 0

    for invoice_id, question, expected in cases:
        print("\nINVOICE:", invoice_id)

        try:
            result = review_case(
                conn, invoices[invoice_id], all_labels[invoice_id], question
            )
        except Exception as error:
            print("ERROR:", type(error).__name__, error)
            continue

        save_run(conn, result)

        print("FINDINGS:", result["findings"])
        print("EXPECTED:", expected)
        print("AI SAID:", result["ai_action"], "-", result["reason"])
        print("GUARDRAILS:", result["problems"])
        print("FINAL:", result["final_action"])

        if result["final_action"] == expected:
            correct += 1
            print("PASS")
        else:
            print("FAIL")

    print("\nCorrect:", correct, "/", len(cases))

    conn.close()