import os
from openai import OpenAI

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"]
)

def review_invoice():
    response = client.chat.completions.create(
        model="openrouter/free",
        messages=[
            {
                "role": "user",
                "content": (
                    "An invoice billed 12 units, "
                    "but only 10 units were received. "
                    "Explain the issue in one sentence."
                )
            }
        ]
    )

    print(response.choices[0].message.content)


if __name__ == "__main__":
    review_invoice()