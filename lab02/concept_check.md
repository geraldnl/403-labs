# Lab 2: Architectures: A ReAct Agent From Scratch: Concept Check

Answer in your own words before the Wednesday session (independent work). Your answers feed Section 2 of your lab report (Concept and classical root).

## Q1. Classify a thermostat, a chess engine and a ReAct agent as reactive, deliberative or hybrid, with one reason each.

_Your answer:_
* **Thermostat (Reactive):** It maps current temperature percepts directly to an action (switching heating/cooling on or off) using condition-action rules without maintaining an internal world model or planning ahead.
* **Chess Engine (Deliberative):** It builds an internal model of the board state and searches/plans future move sequences toward a goal before acting[cite: 3].
* **ReAct Agent (Hybrid):** It combines deliberative multi-step planning in `Thought:` blocks with reactive execution and adaptation to tool `Observation:` results[cite: 3].


## Q2. In the trace above, which lines are percepts, and which are actions?

_Your answer:_
* **Percepts:** The initial user question and every `Observation:` line returned from tool calls or environment feedback (such as `175` or format error notices)[cite: 3].
* **Actions:** Every `Action:` and `Action Input:` chosen by the model (such as `calculator` with `1200 - (4*185 + 3*95)`, and `finish` with the final answer)[cite: 3].


## Q3. Why do we pass `stop=["Observation:"]` when calling the model?

_Your answer:_
Passing `stop=["Observation:"]` prevents the model from generating its own fake `Observation:` text, handing control back to our Python loop so it can run the actual tool and append the true result[cite: 3].


## Q4. Map the trace above to the BDI terms belief, desire and intention.

_Your answer:_
* **Beliefs:** The conversation history and observations gathered so far (the user's budget of GHS 1,200, item prices/quantities, and tool outputs)[cite: 3].
* **Desires:** The goal to find out how much money remains after buying 4 bags of rice at GHS 185 and 3 gallons of oil at GHS 95[cite: 3].
* **Intentions:** The committed step chosen on each turn (`Thought:` + `Action:`), such as calculating the remaining budget via `calculator` and then concluding via `finish`[cite: 3].