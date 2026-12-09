"""The SPADE agent that every other agent in this framework builds on.

It has a name and instructions, reports when it is ready, and answers each
"chat" message with a "chat_reply". Until the LLM is added, the answer is
describe(), whatever the message says.
"""

import logging

from spade.agent import Agent
from spade.behaviour import CyclicBehaviour
from spade.template import Template


class LlmAgent(Agent):
    """A SPADE agent with a name and the instructions for its LLM."""

    def __init__(self, jid, password, *, name, instructions=""):
        super().__init__(jid, password)
        self.agent_name = name
        self.instructions = instructions
        self.logger = logging.getLogger(f"agent:{name}")

    def describe(self):
        """What this agent says about itself. Each kind of agent replaces this."""
        return f"I am {self.agent_name}."

    async def setup(self):
        """SPADE calls this once the agent has connected to the XMPP server."""
        self.add_behaviour(self.ChatInbox(), Template(metadata={"type": "chat"}))
        self.logger.info("[ready] %s", self.jid)

    class ChatInbox(CyclicBehaviour):
        """Answers each "chat" message, one at a time."""

        async def run(self):
            message = await self.receive(timeout=1)
            if message is None:
                return
            self.agent.logger.info("[chat] from %s: %s", message.sender, message.body)
            reply = message.make_reply()
            reply.set_metadata("type", "chat_reply")
            reply.body = self.agent.describe()
            await self.send(reply)
