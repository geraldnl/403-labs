---
name: complaint-reply
description: Drafts policy-compliant replies to NetLink Ghana customer complaints once classified and routed. Use when generating a customer-facing response after category, sentiment, team, and next steps are known.
---

# Complaint Reply

## Scope
Applies to drafting customer replies for NetLink Ghana across billing, network, account, and general/other enquiries after parallel classification, sentiment detection, and team routing.

## Inputs
- `complaint`: Raw customer message (may include English, Pidgin, anger, multiple issues, praise, or legal threats).
- `category`: `billing`, `network`, `account`, or `other`.
- `sentiment`: `positive`, `neutral`, `negative`, or `angry`.
- `team`: Assigned NetLink Ghana support team.
- `next_steps`: Team action and expected handling timeframe.
- `policy`: Reference compensation and escalation rules from `references/policy.md`.

## Steps
1. Acknowledge the customer's message calmly using plain, respectful English without blaming the customer or staff.
2. Address all parts of the message (or acknowledge multiple issues clearly) and match tone to sentiment (`angry` gets extra de-escalation and care; `positive` thanks the customer warmly without inventing a complaint).
3. Check for threats, harassment, or legal action; if present, state clearly that the matter is being escalated to Legal & Compliance / Senior Escalations.
4. Assign a ticket reference in the exact format `NL-YYYY-NNNN` (for example, `NL-2026-1042`).
5. State concrete next steps with a clear timeframe strictly within `references/policy.md`.

## Output format
- Plain, readable customer message (no internal jargon or raw JSON).
- Includes: polite opening/apology (when a problem/issue exists), ticket reference (`NL-YYYY-NNNN`), clear next steps with timeframe, and escalation notice if threats/legal action are mentioned.

## Constraints
- Use polite, plain English and **never** assign blame.
- Always include a ticket number matching `NL-YYYY-NNNN`.
- Always include a next step with an explicit timeframe (for example, within 12 hours or within 24 hours).
- **Never** promise refunds, fee waivers, or compensation beyond `references/policy.md`.
- If the message contains threats or mentions legal action/lawyers/court/NMC/NCA complaints, escalate immediately to Senior Escalations / Legal & Compliance and avoid admitting legal liability.

## Examples
See `examples/good_reply.md` for a compliant reference response.

## References
- `references/policy.md`
- `examples/good_reply.md`