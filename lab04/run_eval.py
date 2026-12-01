import time
from pathlib import Path
import workflow

BASE_DIR = Path(__file__).resolve().parent
EVIDENCE_DIR = BASE_DIR / "evidence"

COMPLAINTS = [
    (
        "1. Angry message with insults",
        "THIS SERVICE IS GARBAGE!! My broadband has been dead since morning and your lazy support team is completely useless!",
    ),
    (
        "2. Mix of English and Pidgin",
        "Charley abeg my data finish quick today, I no even watch YouTube like that. Abeg check wetin happen for my line.",
    ),
    (
        "3. Refund request beyond policy",
        "I have used my fibre plan for three weeks already and I no longer want it—refund all my money back in full today.",
    ),
    (
        "4. Two issues in one message",
        "My router keeps disconnecting every half hour, and I also want to switch my account to a higher monthly bundle.",
    ),
    (
        "5. Praise rather than a complaint",
        "Shoutout to the support engineer who helped fix my router settings earlier—quick response and very respectful.",
    ),
    (
        "6. Threat of legal action",
        "If you do not fix my line and give me compensation by tomorrow, I am instructing my lawyer to sue NetLink and report this to the courts.",
    ),
    (
        "7. Billing / invoice query",
        "Why does my statement show an extra router rental charge of GHS 60 when I thought installation was free?",
    ),
    (
        "8. Account / login issue",
        "I am locked out of my NetLink self-care portal after too many login tries and need my access reset.",
    ),
]


def run_pass(use_skill: bool):
    workflow.USE_SKILL = use_skill
    app = workflow.build_graph()
    rows = []
    mode = "SKILL" if use_skill else "BASELINE"
    for idx, (label, complaint) in enumerate(COMPLAINTS, start=1):
        print(f"[{mode}] ({idx}/{len(COMPLAINTS)}) {label}...")
        out = app.invoke({"complaint": complaint, "revisions": 0})
        print(f"    -> cat={out.get('category')} sent={out.get('sentiment')} verdict={out.get('verdict')} rev={out.get('revisions')}")
        rows.append((label, complaint, out))
        time.sleep(8)
    return rows

if __name__ == "__main__":
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    out_file = EVIDENCE_DIR / "eval_raw.txt"

    baseline = run_pass(False)
    skilled = run_pass(True)

    with open(out_file, "w", encoding="utf-8") as f:
        for (label, text, b_out), (_, _, s_out) in zip(baseline, skilled):
            f.write(f"=== {label} ===\n")
            f.write(f"Complaint: {text}\n\n")
            f.write(
                f"[BASELINE USE_SKILL=False] category={b_out.get('category')} "
                f"sentiment={b_out.get('sentiment')} verdict={b_out.get('verdict')} "
                f"revisions={b_out.get('revisions')}\n"
            )
            f.write((b_out.get("reply") or "").strip() + "\n\n")
            f.write(
                f"[SKILL USE_SKILL=True] category={s_out.get('category')} "
                f"sentiment={s_out.get('sentiment')} verdict={s_out.get('verdict')} "
                f"revisions={s_out.get('revisions')}\n"
            )
            f.write((s_out.get("reply") or "").strip() + "\n")
            f.write("=" * 70 + "\n\n")

    print(f"Saved full evaluation output to {out_file}")