import os
from typing import Literal, TypedDict
from dotenv import load_dotenv
from litellm import completion
from langgraph.graph import StateGraph, START, END

load_dotenv()
MODEL = os.getenv("LLM_MODEL") or "groq/openai/gpt-oss-20b"

Category = Literal["billing", "network", "account", "other"]
Sentiment = Literal["positive", "neutral", "negative", "angry"]

VALID_CATEGORIES = {"billing", "network", "account", "other"}
VALID_SENTIMENTS = {"positive", "neutral", "negative", "angry"}


class State(TypedDict, total=False):
    complaint: str
    category: str
    sentiment: str
    team: str
    next_steps: str
    reply: str
    verdict: str
    revisions: int


def llm(system: str, user: str) -> str:
    model_name = os.getenv("LLM_MODEL") or MODEL
    if not model_name:
        raise RuntimeError("LLM_MODEL is not set in .env or environment.")
    resp = completion(
        model=model_name,
        temperature=0,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    )
    return (resp.choices[0].message.content or "").strip()


CLASSIFY_SYSTEM = """You classify customer complaints for NetLink Ghana (an internet service provider).
Reply with ONLY ONE word from this list: billing, network, account, other.

Category definitions:
- billing: Charges, invoices, mobile money payments, data bundle deductions, or refund requests.
- network: Internet drops, slow speeds, router/ONT issues, fiber outages, or signal loss.
- account: Login/portal access, plan changes, SIM/line registration, or profile/contact updates.
- other: General enquiries, feedback/praise, legal threats, or anything outside billing, network, and account.

Return only the single lowercase label with no punctuation or extra text."""


SENTIMENT_SYSTEM = """You detect customer sentiment in messages to NetLink Ghana.
Reply with ONLY ONE word from this list: positive, neutral, negative, angry.

Sentiment definitions:
- positive: Friendly, grateful, appreciative, or complimentary.
- neutral: Matter-of-fact, calm question or status check without strong emotion.
- negative: Frustrated, disappointed, or dissatisfied, but calm/civil.
- angry: Hostile, yelling (ALL CAPS/exclamation marks), swearing/insults, or threatening escalation.

Return only the single lowercase label with no punctuation or extra text."""


def classify(state: State) -> dict:
    raw = llm(CLASSIFY_SYSTEM, state["complaint"]).lower().strip(" .\"'")
    for label in VALID_CATEGORIES:
        if raw == label or raw.startswith(label):
            return {"category": label}
    return {"category": "other"}


def sentiment(state: State) -> dict:
    raw = llm(SENTIMENT_SYSTEM, state["complaint"]).lower().strip(" .\"'")
    for label in VALID_SENTIMENTS:
        if raw == label or raw.startswith(label):
            return {"sentiment": label}
    return {"sentiment": "neutral"}


def billing(state: State) -> dict:
    return {
        "team": "Billing & Payments Team",
        "next_steps": (
            "Verify transaction/invoice status in the billing ledger, reconcile any MoMo "
            "or card payment reference, and confirm applicable policy credits within 24 hours."
        ),
    }


def network(state: State) -> dict:
    return {
        "team": "Network Operations (NOC)",
        "next_steps": (
            "Run line/ONT diagnostics, check for active fiber outages or cell/node faults in "
            "the customer's area, and schedule field technician dispatch if needed within 12–24 hours."
        ),
    }


def account(state: State) -> dict:
    return {
        "team": "Account & Subscriber Support",
        "next_steps": (
            "Verify account ownership details, apply requested profile/contact/plan updates, "
            "and confirm completion to the customer within 12 hours."
        ),
    }


def other(state: State) -> dict:
    return {
        "team": "Customer Relations & Escalations",
        "next_steps": (
            "Log the general enquiry, feedback, or escalation and assign a specialist "
            "reviewer to respond within 24 hours."
        ),
    }


DRAFT_SYSTEM = """You are a customer support writer for NetLink Ghana.
Write a clear, helpful reply to the customer's complaint using the assigned team and next steps.
Include:
1. A polite apology where appropriate,
2. A ticket reference in the format NL-2026-1042,
3. Clear next steps with a timeframe."""


CHECK_SYSTEM = """You are a quality evaluator for NetLink Ghana customer support replies.
Check whether the draft reply includes ALL THREE required items:
- an apology,
- a ticket number (such as NL-YYYY-NNNN), and
- a next step (with a clear action/timeframe).

Respond on the first line with ONLY PASS or FAIL, followed by a brief one-line reason on the second line."""


REVISE_SYSTEM = """You are revising a NetLink Ghana customer support reply based on quality review feedback.
Fix every issue noted in the review while keeping the reply polite, accurate, and aligned with the assigned team and next steps."""


def draft(state: State) -> dict:
    user_prompt = (
        f"Complaint: {state['complaint']}\n"
        f"Category: {state.get('category', 'other')}\n"
        f"Sentiment: {state.get('sentiment', 'neutral')}\n"
        f"Assigned Team: {state.get('team', 'Customer Relations & Escalations')}\n"
        f"Next Steps: {state.get('next_steps', '')}"
    )
    return {"reply": llm(DRAFT_SYSTEM, user_prompt)}


def check(state: State) -> dict:
    user_prompt = (
        f"Original complaint: {state['complaint']}\n"
        f"Draft reply:\n{state.get('reply', '')}"
    )
    raw = llm(CHECK_SYSTEM, user_prompt).strip()
    first_line = raw.splitlines()[0].strip().upper() if raw else "FAIL"
    verdict = "PASS" if first_line.startswith("PASS") else "FAIL"
    return {"verdict": verdict}


def revise(state: State) -> dict:
    current_revs = state.get("revisions", 0)
    user_prompt = (
        f"Complaint: {state['complaint']}\n"
        f"Assigned Team: {state.get('team', 'Customer Relations & Escalations')}\n"
        f"Next Steps: {state.get('next_steps', '')}\n"
        f"Previous reply:\n{state.get('reply', '')}\n"
        f"Evaluator verdict: {state.get('verdict', 'FAIL')}\n"
        f"Ensure the revised reply includes a polite apology, a ticket number like NL-2026-1042, "
        f"and clear next steps with a timeframe."
    )
    return {
        "reply": llm(REVISE_SYSTEM, user_prompt),
        "revisions": current_revs + 1,
    }


def route_after_check(state: State) -> str:
    if state.get("verdict") == "FAIL" and state.get("revisions", 0) < 1:
        return "revise"
    return END


def route_by_category(state: State) -> str:
    cat = state.get("category", "other")
    return cat if cat in VALID_CATEGORIES else "other"


def build_graph():
    g = StateGraph(State)

    g.add_node("classify", classify)
    g.add_node("sentiment", sentiment)
    g.add_node("join", lambda state: {})
    g.add_node("billing", billing)
    g.add_node("network", network)
    g.add_node("account", account)
    g.add_node("other", other)
    g.add_node("draft", draft)
    g.add_node("check", check)
    g.add_node("revise", revise)

    # Parallelisation -> join -> routing
    g.add_edge(START, "classify")
    g.add_edge(START, "sentiment")
    g.add_edge(["classify", "sentiment"], "join")

    g.add_conditional_edges(
        "join",
        route_by_category,
        {
            "billing": "billing",
            "network": "network",
            "account": "account",
            "other": "other",
        },
    )

    # Chaining: team -> draft -> check
    for team_node in ("billing", "network", "account", "other"):
        g.add_edge(team_node, "draft")

    g.add_edge("draft", "check")

    # Evaluator-optimizer loop (capped at 1 revision)
    g.add_conditional_edges(
        "check",
        route_after_check,
        {
            "revise": "revise",
            END: END,
        },
    )
    g.add_edge("revise", "check")

    return g.compile()


if __name__ == "__main__":
    app = build_graph()

    normal_res = app.invoke({
        "complaint": "My fiber internet has been down since 6am and nobody is picking calls.",
        "revisions": 0,
    })
    print("=== Normal Run ===")
    print("Category:", normal_res.get("category"), "| Sentiment:", normal_res.get("sentiment"))
    print("Verdict:", normal_res.get("verdict"), "| Revisions:", normal_res.get("revisions"))
    print("Reply:\n", normal_res.get("reply"), "\n")

    # Temporarily weaken draft prompt to force FAIL -> revise -> check
    orig_draft_system = DRAFT_SYSTEM
    DRAFT_SYSTEM = (
        "Write a very short one-line note saying your request was noted. "
        "Do not include a ticket number, apology, or timeframe."
    )
    try:
        forced_res = app.invoke({
            "complaint": "I paid GHS 250 via MoMo yesterday but my account still shows unpaid.",
            "revisions": 0,
        })
        print("=== Forced FAIL -> Revise -> Check Run ===")
        print("Verdict:", forced_res.get("verdict"), "| Revisions:", forced_res.get("revisions"))
        print("Final Reply:\n", forced_res.get("reply"))
    finally:
        DRAFT_SYSTEM = orig_draft_system