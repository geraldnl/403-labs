import asyncio
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from dotenv import load_dotenv
from litellm import acompletion
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

load_dotenv()
MODEL = os.getenv("LLM_MODEL")
BASE_DIR = Path(__file__).resolve().parent
LOG_PATH = BASE_DIR / "evidence" / "tool_calls.jsonl"

SYSTEM_PROMPT = """You are a helpful community pharmacy assistant.
Use the available tools to check stock, search items, check expiring stock, and record sales.
Do not guess stock quantities, prices, or expiry dates. If a sale is refused due to insufficient
stock or invalid quantity, clearly explain why to the user.
"""

params = StdioServerParameters(
    command="python",
    args=["server.py"],
    cwd=str(BASE_DIR),
)


def _summarize_result(result_text: str) -> str:
    compact = " ".join(result_text.split())
    return compact[:180] + ("..." if len(compact) > 180 else "")


def append_tool_log(entry: dict) -> None:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


async def ask_agent(session: ClientSession, schemas: list[dict], question: str, max_steps: int = 6) -> str:
    if not MODEL:
        raise RuntimeError("LLM_MODEL is not set in .env or environment")

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question},
    ]

    for _ in range(max_steps):
        resp = await acompletion(
            model=MODEL,
            temperature=0,
            messages=messages,
            tools=schemas,
        )
        msg = resp.choices[0].message
        messages.append(msg.model_dump())

        tool_calls = msg.tool_calls or []
        if not tool_calls:
            return (msg.content or "").strip()

        for tc in tool_calls:
            name = tc.function.name
            try:
                args = json.loads(tc.function.arguments or "{}")
            except json.JSONDecodeError:
                args = {}

            start = time.perf_counter()
            tool_res = await session.call_tool(name, args)
            duration_ms = round((time.perf_counter() - start) * 1000, 2)

            parts = []
            for block in tool_res.content:
                if hasattr(block, "text"):
                    parts.append(block.text)
                else:
                    parts.append(str(block))
            result_str = "\n".join(parts)

            append_tool_log(
                {
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "tool": name,
                    "arguments": args,
                    "result_summary": _summarize_result(result_str),
                    "duration_ms": duration_ms,
                }
            )

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": result_str,
                }
            )

    return "Stopped after reaching maximum tool steps."


async def run_six_questions() -> None:
    questions = [
        "Do we have amoxicillin 500mg?",
        "Which items expire within 60 days?",
        "What do 2 packs of paracetamol cost based on current stock?",
        "Search for any syrup or suspension items in stock.",
        "Record a sale of 1 pack of paracetamol.",
        "Record a sale of 9999 packs of amoxicillin 500mg.",
    ]

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = (await session.list_tools()).tools
            schemas = [
                {
                    "type": "function",
                    "function": {
                        "name": t.name,
                        "description": t.description or "",
                        "parameters": t.inputSchema,
                    },
                }
                for t in tools
            ]

            for i, q in enumerate(questions, start=1):
                answer = await ask_agent(session, schemas, q)
                print(f"Q{i}: {q}\nA{i}: {answer}\n" + "-" * 50)


if __name__ == "__main__":
    asyncio.run(run_six_questions())