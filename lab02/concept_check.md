# Lab 2: Architectures: A ReAct Agent From Scratch: Concept Check

Answer in your own words before the Wednesday session (independent work). Your answers feed Section 2 of your lab report (Concept and classical root).

## Q1. Classify a thermostat, a chess engine and a ReAct agent as reactive, deliberative or hybrid, with one reason each.

_Your answer:_
* **Thermostat (Reactive):** It maps current temperature percepts directly to an immediate action (switching the heater on or off) using condition-action rules without maintaining a world model or planning ahead[cite: 3].
* **Chess Engine (Deliberative):** It maintains an internal representation of the board state, simulates future move sequences, and projects goal-oriented strategies before deciding on a move[cite: 3].
* **ReAct Agent (Hybrid):** It combines dynamic step-by-step planning and deliberation (via `Thought:` blocks) with immediate environment execution and sense-think-act feedback loops (via `Action:` execution and `Observation:` processing)[cite: 3].


## Q2. In the trace above, which lines are percepts, and which are actions?

_Your answer:_
* **Percepts:** The user's initial question and every `Observation:` line fed back into the model (such as tool execution outputs like `1025` or `175`)[cite: 3].
* **Actions:** Every `Action:` and `Action Input:` decision emitted by the LLM (e.g., `Action: calculator`, `Action Input: 4*185 + 3*95`, and `Action: finish`)[cite: 3].


## Q3. Why do we pass `stop=["Observation:"]` when calling the model?

_Your answer:_
We pass `stop=["Observation:"]` to prevent the language model from hallucinating or generating its own fake environment feedback[cite: 3]. Halting output at `Observation:` yields control back to our Python code so it can execute the real tool, safely capture the authentic output, and append the true observation back into the conversation history[cite: 3].


## Q4. Map the trace above to the BDI terms belief, desire and intention.

_Your answer:_
* **Beliefs:** The conversation context accumulated up to each step (the original budget prompt, user constraints, and all past `Observation:` tool returns)[cite: 3].
* **Desires:** The ultimate goal assigned to the agent—determining how much money remains after purchasing 4 bags of rice and 3 gallons of oil out of GHS 1,200[cite: 3].
* **Intentions:** The current plan and committed step selected during each step's `Thought:` and `Action:` block (e.g., first committing to calculate total expenses, then committing to subtract the total from GHS 1,200, and finally committing to invoke `finish`)[cite: 3].