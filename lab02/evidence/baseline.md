# Lab 2 Baseline: Model Without Tools

## Budget Question (3 Runs)
**Prompt:** "I have GHS 1,200. I want 4 bags of rice at GHS 185 each and 3 gallons of oil at GHS 95 each. How much will I have left?"

**Expected calculation:**
- 4 × 185 = 740
- 3 × 95 = 285
- Total spent = 1,025
- Remaining = 1,200 − 1,025 = GHS 175

| Run | Model Response Summary | Arithmetic (Right / Wrong) | Notes |
| --- | --- | --- | --- |
| 1 | Rice: 4 × 185 = GHS 740; Oil: 3 × 95 = GHS 285; Total: GHS 1,025; Remaining: GHS 175 left. | Right | Clear step-by-step arithmetic at `temperature=0`, consistent across runs. |
| 2 | Rice: 4 × 185 = GHS 740; Oil: 3 × 95 = GHS 285; Total: GHS 1,025; Remaining: GHS 175 left. | Right | Identical breakdown and final amount (`GHS 175`). |
| 3 | Rice: 4 × 185 = GHS 740; Oil: 3 × 95 = GHS 285; Total: GHS 1,025; Remaining: GHS 175 left. | Right | Accurate calculation without external tools, though LLM mental math can still drift on harder or multi-step expressions. |

## Factual Questions (2 Runs)

| Question | Model Answer | Accurate (Yes / No) | Tone / Confidence |
| --- | --- | --- | --- |
| What is the capital of the Bono East Region? | Techiman. | Yes | Direct, concise, and matter-of-fact without hedging. |
| When did Ghana become a republic? | 1 July 1960, following the 1957 independence and adoption of the republican constitution with Kwame Nkrumah as first President. | Yes | Highly confident, structured, and authoritative. |