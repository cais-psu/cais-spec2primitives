"""Self-communication: an agent asks itself, and gets what it finds in its own information and documents.

No other agent takes part. The agent's LLM answers from the agent's own
information() and documents only, in a form that code can read. The
conversation with the operator is not used, and nothing of it is remembered.
What the agent then does with the answer, such as keeping it as part of its
own state, is that agent's own code. LlmAgent builds on SelfCommunication, so
every agent has this part.
"""

import json


class SelfCommunication:
    """The part of an agent that asks itself."""

    async def ask_self(self, question, form):
        """Ask this agent's own LLM about what the agent holds. Returns the answer as data that fits the form."""
        return json.loads(await self.ask_llm(question, form=form, memory=False))
