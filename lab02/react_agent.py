import json
import os
import re
import time
from pathlib import Path
from dotenv import load_dotenv
from litellm import completion
from litellm.exceptions import BadRequestError, RateLimitError
from tools import calculator, wiki_lookup

load_dotenv()
MODEL = os.getenv("LLM_MODEL")

SYSTEM_PROMPT = """You are a helpful assistant for a Makola Market trader.
On every step, write plain text using this exact format:

Thought: <your brief reasoning>
Action: calculator | wiki_lookup | finish
Action Input: <input for the action, or final answer if finish>

Actions:
- calculator: write a math expression such as 4*185 + 3*95 or 1200 - 1025
- wiki_lookup: write a Wikipedia page title such as Bono East Region
- finish: write the final answer to the user

Rules:
- Use calculator for math instead of doing arithmetic mentally.
- Stop right after Action Input and wait for Observation:.
"""

ACTION_RE = re.compile(r"Action:\s*(\w+)\s*\nAction Input:\s*(.*)", re.DOTALL)
FAILED_GEN_RE = re.compile(r'"failed_generation"\s*:\s*"((?:\\.|[^"\\])*)"')
TOOLS = {
    "calculator": calculator,
    "wiki_lookup": wiki_lookup,
}


def parse(text: str):
    match = ACTION_RE.search(text or "")
    if not match:
        return None, None
    return match.group(1).strip(), match.group(2).strip()


def recover_from_tool_use_failed(err: BadRequestError):
    msg = str(err)
    m = FAILED_GEN_RE.search(msg)
    if not m:
        return None, None
    try:
        raw_payload = json.loads(f'"{m.group(1)}"')
        data = json.loads(raw_payload)
        name = data.get("name")
        args = data.get("arguments", {})
        if isinstance(args, str):
            args = json.loads(args)
        if name == "calculator" and isinstance(args, dict):
            expr = args.get("expression") or next(iter(args.values()), "")
            return "calculator", str(expr)
        if name == "wiki_lookup" and isinstance(args, dict):
            title = args.get("title") or args.get("query") or next(iter(args.values()), "")
            return "wiki_lookup", str(title)
    except Exception:
        return None, None
    return None, None


def call_model_with_retry(messages: list[dict], max_retries: int = 4):
    wait_seconds = 3
    for attempt in range(1, max_retries + 1):
        try:
            return completion(
                model=MODEL,
                temperature=0,
                messages=messages,
                stop=["Observation:"],
            )
        except RateLimitError:
            if attempt == max_retries:
                raise
            time.sleep(wait_seconds)
            wait_seconds *= 2


def run_agent(question: str, max_steps: int = 6, trace_path: Path | None = None) -> str:
    if not MODEL:
        raise RuntimeError("LLM_MODEL is not set in .env or environment")

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question},
    ]
    lines = [f"Question: {question}\n"]
    final_answer = None

    for step in range(1, max_steps + 1):
        try:
            resp = call_model_with_retry(messages)
            reply = (resp.choices[0].message.content or "").strip()
            action, action_input = parse(reply)
            step_log = reply
        except BadRequestError as err:
            action, action_input = recover_from_tool_use_failed(err)
            if action is None:
                obs = (
                    "Invalid format. Reply in plain text using:\n"
                    "Thought: <reasoning>\n"
                    "Action: calculator | wiki_lookup | finish\n"
                    "Action Input: <input>"
                )
                lines.append(f"Step {step}:\n[BadRequestError: {err}]")
                messages.append({"role": "user", "content": f"Observation: {obs}"})
                lines.append(f"Observation: {obs}\n")
                continue
            reply = f"Thought: Recovered tool call from API error.\nAction: {action}\nAction Input: {action_input}"
            step_log = f"{reply}\n[Recovered from Groq tool_use_failed]"

        messages.append({"role": "assistant", "content": reply})
        lines.append(f"Step {step}:\n{step_log}")

        if action is None:
            obs = (
                "Invalid format. Use:\n"
                "Thought: <reasoning>\n"
                "Action: calculator | wiki_lookup | finish\n"
                "Action Input: <input>"
            )
            messages.append({"role": "user", "content": f"Observation: {obs}"})
            lines.append(f"Observation: {obs}\n")
            continue

        if action == "finish":
            final_answer = action_input
            lines.append(f"\nFinal Answer: {final_answer}")
            break

        if action not in TOOLS:
            obs = f"Unknown action '{action}'. Use only calculator, wiki_lookup, or finish."
            messages.append({"role": "user", "content": f"Observation: {obs}"})
            lines.append(f"Observation: {obs}\n")
            continue

        result = TOOLS[action](action_input)
        messages.append({"role": "user", "content": f"Observation: {result}"})
        lines.append(f"Observation: {result}\n")

    if final_answer is None:
        final_answer = f"Stopped after reaching max_steps ({max_steps})."
        lines.append(f"\nFinal Answer: {final_answer}")

    trace_text = "\n".join(lines)
    print(trace_text)
    print("-" * 40)

    if trace_path is not None:
        trace_path.parent.mkdir(parents=True, exist_ok=True)
        trace_path.write_text(trace_text, encoding="utf-8")

    return final_answer


if __name__ == "__main__":
    evidence_dir = Path(__file__).resolve().parent / "evidence"
    cases = [
        (
            "trace_1.txt",
            "I have GHS 1,200. I want 4 bags of rice at GHS 185 each and "
            "3 gallons of oil at GHS 95 each. How much will I have left?",
        ),
        (
            "trace_2.txt",
            "Look up Ghana on Wikipedia, and calculate 1200 - (4*185 + 3*95).",
        ),
        (
            "trace_3.txt",
            "Look up the capital of the Bono East Region on Wikipedia and "
            "calculate 850 + 350.",
        ),
        (
            "trace_4.txt",
            "Look up Nonexistent Makola Spice Vault 99999 on Wikipedia.",
        ),
        (
            "trace_5.txt",
            "Give a polite one-sentence greeting to a customer at Makola Market.",
        ),
        (
            "trace_6.txt",
            "rice 5x190 oil 2x110 budget 1500 remain??",
        ),
    ]

    for idx, (fname, q) in enumerate(cases):
        run_agent(q, max_steps=6, trace_path=evidence_dir / fname)
        if idx < len(cases) - 1:
            time.sleep(8)