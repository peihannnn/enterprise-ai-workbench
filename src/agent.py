from src.ai_client import client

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


if __name__ == "__main__":
    question = "Invoice 903 bills 100 chairs on PO 103. How many chairs actually arrived?"

    response = client.chat.completions.create(
        model="openrouter/free",
        messages=[{"role": "user", "content": question}],
        tools= TOOLS,
    )

    message = response.choices[0].message

    for call in message.tool_calls or []:
        print(call.function.name, call.function.arguments)