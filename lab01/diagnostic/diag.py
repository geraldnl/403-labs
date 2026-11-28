import os
from pathlib import Path
from dotenv import load_dotenv
from litellm import completion

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
QUESTIONS_PATH = BASE_DIR / "questions.txt"
ANSWERS_PATH = BASE_DIR / "answers.md"


def load_questions(path: Path) -> list[str]:
    if not path.exists():
        raise FileNotFoundError(f"Questions file not found: {path}")
    lines = [line.strip() for line in path.read_text(encoding="utf-8").splitlines()]
    return [line for line in lines if line]


def main() -> None:
    model = os.getenv("LLM_MODEL", "").strip()
    if not model:
        print("Error: LLM_MODEL is not set in environment or .env. Exiting cleanly.")
        return

    try:
        questions = load_questions(QUESTIONS_PATH)
    except FileNotFoundError as exc:
        print(f"Error: {exc}")
        return

    if not questions:
        print("No questions found in questions.txt.")
        return

    sections: list[str] = ["# Diagnostic Answers\n"]
    total_prompt_tokens = 0
    total_completion_tokens = 0
    total_tokens_all = 0

    for idx, question in enumerate(questions, start=1):
        try:
            resp = completion(
                model=model,
                messages=[
                    {"role": "system", "content": "You are a concise, accurate AI systems tutor."},
                    {"role": "user", "content": question},
                ],
                temperature=0,
            )
            answer = (resp.choices[0].message.content or "").strip()
            usage = getattr(resp, "usage", None)

            prompt_tok = getattr(usage, "prompt_tokens", 0) or 0
            comp_tok = getattr(usage, "completion_tokens", 0) or 0
            tot_tok = getattr(usage, "total_tokens", 0) or (prompt_tok + comp_tok)

            total_prompt_tokens += prompt_tok
            total_completion_tokens += comp_tok
            total_tokens_all += tot_tok

            sections.append(
                f"## Question {idx}\n"
                f"**Prompt:** {question}\n\n"
                f"**Answer:** {answer}\n\n"
                f"**Token Usage:** prompt={prompt_tok}, completion={comp_tok}, total={tot_tok}\n"
            )
        except Exception as exc:
            sections.append(
                f"## Question {idx}\n"
                f"**Prompt:** {question}\n\n"
                f"**Answer:** *[Error calling model: {exc}]*\n\n"
                f"**Token Usage:** prompt=0, completion=0, total=0\n"
            )

    sections.append(
        "## Summary Usage\n"
        f"- **Model:** `{model}`\n"
        f"- **Total Prompt Tokens:** {total_prompt_tokens}\n"
        f"- **Total Completion Tokens:** {total_completion_tokens}\n"
        f"- **Total Tokens:** {total_tokens_all}\n"
    )

    ANSWERS_PATH.write_text("\n".join(sections), encoding="utf-8")
    print(f"Wrote {len(questions)} answers to {ANSWERS_PATH}")


if __name__ == "__main__":
    main()