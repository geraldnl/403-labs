# Lab 3: Percepts and Actions as Tools: Function Calling and MCP: Concept Check

Answer in your own words before the Wednesday session (independent work). Your answers feed Section 2 of your lab report (Concept and classical root).

## Q1. List one advantage and one disadvantage of native function calling compared with the Lab 2 text protocol.

_Your answer:_
* **Advantage:** Structured API-level JSON schemas enforce parameter types and names at the provider level, eliminating custom regex parsing errors and text-formatting hallucinations common in manual `Thought:`/`Action:` parsing.
* **Disadvantage:** Increased context window overhead from passing heavy JSON schema definitions on every call, alongside provider-specific API constraints that can fail if the model emits invalid JSON types.


## Q2. In MCP, what is the difference between a tool and a resource? Give a pharmacy example of each.

_Your answer:_
* **Tool:** An executable function exposed by the MCP server that side-effects or performs parametric actions with state changes or calculations (e.g., `record_sale(item, qty)` to update stock counts).
* **Resource:** A read-only, URI-addressable data source exposed by the MCP server for context retrieval without side-effects (e.g., `pharmacy://stock/summary` or `pharmacy://catalog/amoxicillin` returning raw stock metadata).


## Q3. Why should `record_sale` check the quantity even though the system prompt already says "never oversell"?

_Your answer:_
System prompts act as advisory guidance that language models can ignore, misunderstand, or bypass under ambiguous user input or prompt injection. Enforcing inventory limits inside Python code provides a hard deterministic safety constraint that physically prevents stock quantities from going below zero regardless of what the LLM requests.


## Q4. Which messages in the worked example are percepts?

_Your answer:_
The initial user query asking for item availability and every subsequent `role: "tool"` message returning raw JSON tool execution data (such as the returned stock row for amoxicillin 500mg) fed back into the model context.