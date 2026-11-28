# Diagnostic Answers

## Question 1
**Prompt:** What are the four components of a PEAS description?

**Answer:** The four components of a PEAS description are:

1. **Performance measure** – the criteria that define success.  
2. **Environment** – the external world the agent operates in.  
3. **Actuators** – the means by which the agent can act.  
4. **Sensors** – the means by which the agent perceives the environment.

**Token Usage:** prompt=95, completion=229, total=324

## Question 2
**Prompt:** Why does a conversational agent need to maintain message history across turns?

**Answer:** A conversational agent must keep the dialogue history to stay coherent, relevant, and useful.  
Key reasons:

| Why history matters | What it enables |
|---------------------|-----------------|
| **Context tracking** | Understands what the user has already said, so it can answer follow‑ups correctly. |
| **Coreference resolution** | Links pronouns (“he”, “it”) and references (“that”) back to earlier entities. |
| **Intent continuity** | Detects when a user is still pursuing the same goal or has shifted to a new one. |
| **State management** | Keeps track of variables (e.g., chosen options, preferences, partial answers) across turns. |
| **Avoiding contradictions** | Ensures new responses don’t conflict with earlier statements. |
| **Personalization** | Remembers user preferences or past interactions to tailor replies. |
| **Safety & compliance** | Allows monitoring of the conversation for policy violations or escalation triggers. |

Without history, the agent would treat each turn as isolated, leading to repetitive, irrelevant, or contradictory answers and a poor user experience.

**Token Usage:** prompt=97, completion=382, total=479

## Question 3
**Prompt:** What is the difference between a partially observable environment and a stochastic environment?

**Answer:** **Partial Observability vs. Stochasticity**

| Feature | What it means | Typical model | Example |
|---------|----------------|---------------|---------|
| **Partial Observability** | The agent cannot see the full underlying state of the environment. It receives an *observation* that is a (possibly noisy) function of the true state. | Partially Observable Markov Decision Process (POMDP) | A robot navigating a maze with only a local camera view. |
| **Stochasticity** | The environment’s dynamics (state transitions, rewards, observations) are probabilistic. Even with full knowledge of the current state, the next state is not deterministic. | Markov Decision Process (MDP) with stochastic transitions | A dice‑rolling game where the outcome is random. |

### Key Differences

| Aspect | Partial Observability | Stochasticity |
|--------|-----------------------|---------------|
| **Source of uncertainty** | *Hidden state* – the true state exists but the agent cannot perceive it fully. | *Randomness in dynamics* – the same state can lead to different next states with certain probabilities. |
| **Observability** | Observations may be deterministic or stochastic, but the *state* itself is hidden. | The state is usually fully observable; uncertainty comes from transition probabilities. |
| **Agent’s knowledge** | Must maintain a belief (probability distribution over states) or use memory/history to infer the state. | Can act optimally given the current state; uncertainty is handled by planning over probability distributions of future states. |
| **Overlap** | A POMDP can also be stochastic (transitions and observations can be probabilistic). | A stochastic MDP can be partially observable if the agent’s sensors are noisy, but this is then a POMDP. |
| **Typical challenge** | State estimation, belief‑state tracking, planning under uncertainty about the current state. | Planning under uncertainty about future outcomes, risk‑sensitive decision making. |

### Quick Takeaway

- **Partial observability** = *“I don’t know the full state.”*  
- **Stochasticity** = *“Even if I know the state, the next state is random.”*

They are orthogonal concepts: an environment can be fully observable but stochastic, partially observable but deterministic, or both partially observable and stochastic.

**Token Usage:** prompt=98, completion=639, total=737

## Summary Usage
- **Model:** `groq/openai/gpt-oss-20b`
- **Total Prompt Tokens:** 290
- **Total Completion Tokens:** 1250
- **Total Tokens:** 1540
