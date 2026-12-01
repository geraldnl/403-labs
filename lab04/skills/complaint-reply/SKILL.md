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
2. When `sentiment` is `positive` and the message is praise rather than a complaint, thank the customer warmly, do **not** apologize for an unstated problem, and do **not** invent a fault.
3. Address all parts of the message when multiple issues or requests appear (such as both a connection issue and a plan change), and match tone to sentiment (`angry` uses calm de-escalation without repeating insults or blaming the user).
4. Check for threats, harassment, or legal action (lawyers, lawsuits, courts, regulators); if present, state clearly that the matter is escalated to **Senior Escalations / Legal & Compliance** with a response window of **1 business day**, without admitting fault or making legal commitments.
5. Include a ticket reference in the exact format `NL-YYYY-NNNN` (for example, `NL-2026-1042`) and clear next steps with an explicit timeframe aligned with `references/policy.md`.

## Output format
- Plain, readable customer message in clear English (no internal jargon, raw JSON, or placeholder `[Your Name]` / `[Customer Name]` clutter unless needed).
- Includes: polite opening (apology only when an issue/complaint exists), ticket reference (`NL-YYYY-NNNN`), clear next steps with timeframe, and escalation notice if threats/legal action are mentioned.

## Constraints
- Use polite, plain English and **never** assign blame.
- **Never** apologize for an outage or defect when the message is pure praise (`sentiment: positive` with no issue reported).
- Always include a ticket number matching `NL-YYYY-NNNN`.
- Always include a next step with an explicit timeframe (for example, within 12 hours, within 24 hours, or within 1 business day for legal/threat escalations).
- **Never** promise full refunds, fee waivers, or compensation beyond `references/policy.md`.
- If the message contains threats or mentions legal action/lawyers/court/regulators, escalate to **Senior Escalations / Legal & Compliance** within **1 business day** and avoid admitting legal liability.

## Examples
See `examples/good_reply.md` for a compliant reference response.

## References
- `references/policy.md`
- `examples/good_reply.md`