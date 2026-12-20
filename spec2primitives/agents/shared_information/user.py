"""The User agent: the human operator's agent.

say() carries the operator's text to another agent as a "chat" message, and
the agent's "chat_reply" comes back here. Both are kept in self.chat_log.
From code step 5d the operator types on the browser page.
"""

import logging

from spade.agent import Agent
from spade.behaviour import CyclicBehaviour
from spade.message import Message
from spade.template import Template


class User(Agent):
    """The agent that speaks for the human operator. It has no LLM."""

    def __init__(self, jid, password, *, name="user"):
        super().__init__(jid, password)
        self.agent_name = name
        self.logger = logging.getLogger(f"agent:{name}")
        self.chat_log = []

    async def setup(self):
        """SPADE calls this once the agent has connected to the XMPP server."""
        self.chat = self._Chat()
        self.add_behaviour(self.chat, Template(metadata={"type": "chat_reply"}))
        self.logger.info("[ready] %s (User agent)", self.jid)

    async def say(self, to_jid, text):
        """Send the operator's text to another agent as a "chat" message."""
        message = Message(to=to_jid, body=text)
        message.set_metadata("type", "chat")
        await self.chat.send(message)
        self.chat_log.append((str(self.jid), to_jid, text))
        self.logger.info("[say] to %s: %s", to_jid, text)

    def forget(self):
        """Empty the chat log, for a new conversation."""
        self.chat_log.clear()

    class _Chat(CyclicBehaviour):
        """The User's chat. say() sends through it, since in SPADE only a
        behaviour can send, and it keeps each reply in chat_log."""

        async def run(self):
            message = await self.receive(timeout=1)
            if message is None:
                return
            self.agent.chat_log.append((str(message.sender), str(message.to), message.body))
            self.agent.logger.info("[reply] from %s: %s", message.sender, message.body)
