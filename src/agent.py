import json
import sqlite3

from src.recommendation import Recommendation
from src.ai_client import client
from src.tools import (
    lookup_po, 
    lookup_receipts,
    search_emails,
    check_vendor_history,
)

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

    return "Stopped: too many steps"

POLICY = """You decide what to do with a problem invoice, using the findings you are given.

Company policy:
- approve: the findings fully explain the problem, and the full amount is owed now
- hold: some of the amount is not owed yet, or must be corrected first
- investigate: the findings are insufficient or conflicting, and more information is needed before making a decision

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

if __name__ == "__main__":
    conn = sqlite3.connect("workbench.db")
    conn.row_factory = sqlite3.Row

    question = (
        "Invoice 903 from vendor 1 bills 100 chairs on PO 103. "
        "Were all 100 received? If not, find out why."
    )
    findings = investigate(conn, question)

    print("FINDINGS:", findings)

    decision = decide(findings)

    print("DECISION:", decision)

    conn.close()