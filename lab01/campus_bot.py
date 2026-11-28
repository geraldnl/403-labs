import os
from pathlib import Path
from dotenv import load_dotenv
from litellm import completion

load_dotenv()
MODEL = os.getenv("LLM_MODEL")
FACTS_PATH = Path(__file__).with_name("facts.md")


def load_facts() -> str:
    return FACTS_PATH.read_text(encoding="utf-8").strip()


def build_system_prompt(facts: str) -> str:
    return f"""You are the Campus Info Bot for the Computer Science Department.

Rules (Performance Measure):
- Answer only using the facts provided below.
- If the answer is not in the facts, say you do not have that information and direct the student to the General Office (Room CS-12).
- You can only reply with text. Do not claim to register courses, book rooms, change records, or take external actions.
- Keep replies clear, polite, and concise.

Department Facts:
{facts}
"""


def main() -> None:
    if not MODEL:
        print("LLM_MODEL is not set. Check your .env file.")
        return

    facts = load_facts()
    messages = [{"role": "system", "content": build_system_prompt(facts)}]
    print("Campus Info Bot ready. Type 'quit' to exit.")

    while True:
        user_input = input("You: ").strip()
        if not user_input:
            continue
        if user_input.lower() == "quit":
            break

        messages.append({"role": "user", "content": user_input})
        resp = completion(model=MODEL, messages=messages, temperature=0)
        reply = resp.choices[0].message.content.strip()
        messages.append({"role": "assistant", "content": reply})
        print(f"Bot: {reply}\n")


if __name__ == "__main__":
    main()