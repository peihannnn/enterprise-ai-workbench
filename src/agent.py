import json
import sqlite3

from src.ai_client import client
from src.tools import lookup_po, lookup_receipts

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
]

TOOL_FUNCTIONS = {
    "lookup_po": lookup_po,
    "lookup_receipts": lookup_receipts,
}

if __name__ == "__main__":
    conn = sqlite3.connect("workbench.db")
    conn.row_factory = sqlite3.Row
    question = "Invoice 903 bills 100 chairs on PO 103. How many chairs actually arrived?"
    
    messages = [{"role": "user", "content": question}]

    response = client.chat.completions.create(
        model="openrouter/free",
        messages=[{"role": "user", "content": question}],
        tools= TOOLS,
    )

    message = response.choices[0].message
    
    messages.append(message)

    for call in message.tool_calls or []:
        function = TOOL_FUNCTIONS[call.function.name]
        args = json.loads(call.function.arguments)
        result = function(conn, args["po_id"])
        print("TOOL:", call.function.name, result)

        messages.append({
            "role": "tool",
            "tool_call_id": call.id,
            "content": json.dumps(result),
        })

    final = client.chat.completions.create(
        model="openrouter/free",
        messages=messages,
        tools=TOOLS,
    )

    print("AI:", final.choices[0].message.content)

    conn.close()
    