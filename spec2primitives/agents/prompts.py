"""The prompts: the texts given to every agent's LLM.

To change what the LLMs are told, change the text here. An agent's own
instructions are not here: they are part of its setup in initialization/.
"""

# Given with every message.
RULES = (
    "Answer only from the information below and the documents you are given. "
    "Use every name exactly as it is written there. "
    "If the answer is not there, say that it is missing. Do not guess."
)

# Added when the agent can ask other agents.
ASK_RULE = (
    "A fact that another agent holds is not missing: ask that agent with the ask_agent tool, "
    "and say in your answer which agent each fact came from."
)

# How another agent's question is given to the LLM (agent_to_agent.py). With the names in it, the agent
# knows who asks, and its answer says whose each fact is, so the asking agent cannot take a fact for its own.
QUESTION_FROM_AGENT = (
    "The agent {asker} asks you: {question}\n"
    'In your answer, write the name {name} with each fact of yours, not "my" or "your".'
)

# Given when the LLM has asked as often as it may (MAX_ASKS in settings.py).
NO_MORE_ASKS = "You cannot ask another agent again. Answer now with what you know, and say plainly what you could not find out."
