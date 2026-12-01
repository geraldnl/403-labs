import csv
import json
import os
from dotenv import load_dotenv
from litellm import completion

load_dotenv()
MODEL = os.getenv("LLM_MODEL")
DATA = "data/pharmacy_stock.csv"


def check_stock(item: str, strength: str = "") -> list[dict]:
    with open(DATA, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    matched = [r for r in rows if item.lower() in r["item"].lower()]
    if strength:
        matched = [r for r in matched if strength.lower() in r["strength"].lower()]
    return matched


TOOLS = {"check_stock": check_stock}
tool_schemas = [
    {
        "type": "function",
        "function": {
            "name": "check_stock",
            "description": (
                "Check pharmacy stock rows matching an item name and optional "
                "strength (such as '500mg')."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "item": {"type": "string", "description": "Medicine or item name"},
                    "strength": {"type": "string", "description": "Optional strength, e.g. 500mg"},
                },
                "required": ["item"],
            },
        },
    }
]

messages = [
    {"role": "system", "content": "You are a helpful pharmacy stock assistant."},
    {"role": "user", "content": "Do we have amoxicillin 500mg?"},
]

resp = completion(model=MODEL, temperature=0, messages=messages, tools=tool_schemas)
msg = resp.choices[0].message
messages.append(msg.model_dump())

for tc in msg.tool_calls or []:
    args = json.loads(tc.function.arguments)
    result = TOOLS[tc.function.name](**args)
    messages.append(
        {
            "role": "tool",
            "tool_call_id": tc.id,
            "content": json.dumps(result),
        }
    )

final_resp = completion(model=MODEL, temperature=0, messages=messages, tools=tool_schemas)
print(final_resp.choices[0].message.content)