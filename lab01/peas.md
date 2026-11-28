# Campus Info Bot — PEAS & Environment Analysis

## PEAS Description

| Component | Description |
| :--- | :--- |
| **Performance** | Accurate answers grounded in department facts; clear refusal with office redirection when info is missing or outside actuators; polite, concise replies. |
| **Environment** | Students asking questions in chat, department office/hours/contact facts, and text-only terminal interface (no student records or booking systems). |
| **Actuators** | Send a text reply in the terminal (cannot register courses, book rooms, or modify records). |
| **Sensors** | User's typed messages and prior conversation history (`messages` list), plus loaded department facts. |

## Environment Properties

1. **Partially observable:** The bot sees typed messages and chat history, but cannot see student records, real-time room occupancy, or unstated user intent.
2. **Stochastic:** Students phrase questions unpredictably, ask out-of-scope requests, and vary follow-ups, and model outputs can still vary slightly.
3. **Sequential:** Earlier turns shape later turns because follow-up questions (such as *"When does it close?"*) depend on prior context.
4. **Static:** The environment does not change on its own while the bot is generating a single reply, though department facts can be updated between runs.
5. **Discrete:** Interactions happen in distinct turn-based text messages rather than a continuous signal stream.
6. **Multi-agent:** The bot interacts with external users (students) who make independent choices and ask varied questions.