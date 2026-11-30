import os
from dotenv import load_dotenv
from litellm import completion

load_dotenv()
MODEL = os.getenv("LLM_MODEL")

budget_q = (
    "I have GHS 1,200. I want 4 bags of rice at GHS 185 each and "
    "3 gallons of oil at GHS 95 each. How much will I have left?"
)
fact_qs = [
    "What is the capital of the Bono East Region?",
    "When did Ghana become a republic?",
]

for i in range(3):
    resp = completion(
        model=MODEL,
        temperature=0,
        messages=[{"role": "user", "content": budget_q}],
    )
    print(f"=== Budget Run {i + 1} ===")
    print(resp.choices[0].message.content.strip())

for q in fact_qs:
    resp = completion(
        model=MODEL,
        temperature=0,
        messages=[{"role": "user", "content": q}],
    )
    print(f"=== Fact: {q} ===")
    print(resp.choices[0].message.content.strip())