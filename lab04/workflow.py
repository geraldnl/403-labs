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
    if not MODEL:
        raise RuntimeError("LLM_MODEL is not set in .env or environment.")
    resp = completion(
        model=MODEL,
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
    # Normalize if the model adds minor extra words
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

    # Parallelisation from START into classify and sentiment, then join
    g.add_edge(START, "classify")
    g.add_edge(START, "sentiment")
    g.add_edge(["classify", "sentiment"], "join")

    # Routing by category to the matching team node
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

    for team_node in ("billing", "network", "account", "other"):
        g.add_edge(team_node, END)

    return g.compile()



if __name__ == "__main__":
    app = build_graph()

    print("=== Mermaid Graph ===")
    print(app.get_graph().draw_mermaid())
    print("=====================\n")

    sample_complaints = [
        "My fiber internet has been down since 6am and nobody is picking calls.",
        "I paid GHS 250 via MoMo yesterday but my account still shows unpaid.",
        "How do I update the email address on my NetLink account?",
    ]

    for idx, text in enumerate(sample_complaints, start=1):
        result = app.invoke({"complaint": text})
        print(f"Sample {idx}: {text}")
        print(f"  -> category:   {result.get('category')}")
        print(f"  -> sentiment:  {result.get('sentiment')}")
        print(f"  -> team:       {result.get('team')}")
        print(f"  -> next_steps: {result.get('next_steps')}\n")