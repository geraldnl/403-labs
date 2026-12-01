# Lab 4: Defined Workflows and Reusable Agent Skills (SKILL.md): Concept Check

Answer in your own words before the Wednesday session (independent work). Your answers feed Section 2 of your lab report (Concept and classical root).

## Q1. A bank wants every loan enquiry classified as personal, business or mortgage and answered by a specialist template. Which pattern is this? Workflow or agent?

_Your answer:_
This is a **workflow** (specifically **routing**). The designer sets the steps and branches ahead of time—classify the enquiry into one of three categories, pick the matching template, and fill it in—rather than letting the model choose its own multi-step path dynamically[cite: 3].

## Q2. Name the five workflow patterns and give a one-line Ghanaian business example of each.

_Your answer:_
* **Prompt chaining:** Draft a mobile money merchant onboarding summary from a form, then run a second step that checks for missing required fields before saving it[cite: 3].
* **Routing:** Classify an incoming NetLink Ghana complaint as billing, network, account, or other and send it to that specific team's branch[cite: 3].
* **Parallelisation:** Run topic classification and sentiment detection at the same time on an incoming customer message before merging both results[cite: 3].
* **Orchestrator–worker:** Have an orchestrator split a multi-branch retail stock check across store workers and combine their replies at the end[cite: 3].
* **Evaluator–optimizer:** Draft a customer support reply, check whether it includes an apology, ticket ID, and next step, and revise it once if any are missing[cite: 3].

## Q3. Why is the `description` field the most important line in a SKILL.md?

_Your answer:_
Because it tells the system *when* the skill applies[cite: 3]. If the `description` is vague or misses the trigger conditions, the skill may never be selected when needed, no matter how good the instructions inside the body are[cite: 3].

## Q4. Should "look up a customer's balance" be a skill or a tool? Why?

_Your answer:_
It should be a **tool** because it reads external state or data rather than just guiding how the model writes or formats a response[cite: 3]. A skill packages reusable rules, steps, and examples for a task type, whereas a tool gives the system an actual capability/percept interface to fetch data or act on the environment[cite: 3].