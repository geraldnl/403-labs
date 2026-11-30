import os
import re
from pathlib import Path
from dotenv import load_dotenv
from litellm import completion
from tools import calculator, wiki_lookup

load_dotenv()
MODEL = os.getenv("LLM_MODEL")

SYSTEM_PROMPT = """You are a helpful assistant for a Makola Market trader.
Answer questions step by step using this exact format on every turn:

Thought: <your reasoning>
Action: calculator | wiki_lookup | finish
Action Input: <input for the tool, or the final answer if finish>

Available tools:
- calculator: evaluate arithmetic expressions like "4*185 + 3*95" or "1200 - 1025".
- wiki_lookup: look up a topic title on Wikipedia, such as "Bono East Region".
- finish: provide the final answer once you have enough information.

Rules:
- Always use calculator for arithmetic rather than doing math in your head.
- Do not write Observation: yourself; wait for the environment to provide it.
- When ready to give the final answer, set Action to finish and put the final response in Action Input.
"""

ACTION_RE = re.compile(r"Action:\s*(\w+)\s*\nAction Input:\s*(.*)", re.DOTALL)
TOOLS = {
    "calculator": calculator,
    "wiki_lookup": wiki_lookup,
}


def parse(text: str):
    match = ACTION_RE.search(text or "")
    if not match:
        return None, None
    return match.group(1).strip(), match.group(2).strip()


def run_agent(question: str, max_steps: int = 6, trace_path: Path | None = None) -> str:
    if not MODEL:
        raise RuntimeError("LLM_MODEL is not set in environment or .env")

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question},
    ]
    trace_lines = [f"Question: {question}\n"]
    final_answer = None

    for step in range(1, max_steps + 1):
        resp = completion(
            model=MODEL,
            temperature=0,
            messages=messages,
            stop=["Observation:"],
        )
        reply = (resp.choices[0].message.content or "").strip()
        messages.append({"role": "assistant", "content": reply})
        trace_lines.append(f"--- Step {step} ---\n{reply}")

        action, action_input = parse(reply)

        if action is None:
            obs = (
                "Invalid format. Reply using exactly:\n"
                "Thought: <reasoning>\n"
                "Action: calculator | wiki_lookup | finish\n"
                "Action Input: <input>"
            )
            messages.append({"role": "user", "content": f"Observation: {obs}"})
            trace_lines.append(f"Observation: {obs}\n")
            continue

        if action == "finish":
            final_answer = action_input
            trace_lines.append(f"\nFinal Answer: {final_answer}")
            break

        if action not in TOOLS:
            obs = (
                f"Unknown action '{action}'. Choose only from: "
                "calculator, wiki_lookup, finish."
            )
            messages.append({"role": "user", "content": f"Observation: {obs}"})
            trace_lines.append(f"Observation: {obs}\n")
            continue

        result = TOOLS[action](action_input)
        messages.append({"role": "user", "content": f"Observation: {result}"})
        trace_lines.append(f"Observation: {result}\n")

    if final_answer is None:
        final_answer = (
            f"Stopped after reaching max_steps ({max_steps}) without a final answer."
        )
        trace_lines.append(f"\nFinal Answer: {final_answer}")

    full_trace = "\n".join(trace_lines)
    print(full_trace)
    print("=" * 50)

    if trace_path is not None:
        trace_path.parent.mkdir(parents=True, exist_ok=True)
        trace_path.write_text(full_trace, encoding="utf-8")

    return final_answer


if __name__ == "__main__":
    evidence_dir = Path(__file__).resolve().parent / "evidence"
    tasks = [
        (
            "trace_1.txt",
            "I have GHS 1,200. I want 4 bags of rice at GHS 185 each and "
            "3 gallons of oil at GHS 95 each. How much will I have left?",
        ),
        (
            "trace_2.txt",
            "What is the population of Ghana according to Wikipedia, and if each "
            "of 5 stalls sells 24 items, how many items is that in total?",
        ),
        (
            "trace_3.txt",
            "Look up the capital of the Bono East Region on Wikipedia and "
            "calculate 500 minus 175.",
        ),
        (
            "trace_4.txt",
            "Look up Zxqvblorp Market Stall Dimensions 9999 on Wikipedia.",
        ),
        (
            "trace_5.txt",
            "Say hello politely to a market trader in one short sentence.",
        ),
        (
            "trace_6.txt",
            "rice 6x 140 oil2x88 left from 2000???",
        ),
    ]

    for filename, q in tasks:
        run_agent(q, max_steps=6, trace_path=evidence_dir / filename)