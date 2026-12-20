"""The User agent: the human operator's agent.

say() carries the operator's text to another agent as a "chat" message, and
the agent's "chat_reply" comes back here. Both are kept in self.chat_log.
From code step 5d the operator types on the browser page.

self.waiting holds the agents a reply is still awaited from, so that the page
can show that it is waiting. self.choices holds the answers that came with
the CCA's last clarification question, so that the page can offer them as buttons.
"""

import json
import logging
import time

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
        self.waiting = {}  # the address of each agent a reply is awaited from, and when the wait began
        self.choices = []  # the answers offered with the last clarification question, until the operator's next message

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
        self.waiting[to_jid] = time.monotonic()
        self.choices = []
        self.logger.info("[say] to %s: %s", to_jid, text)

    def waiting_for(self):
        """Return the address of each agent a reply is awaited from, with the seconds waited so far."""
        now = time.monotonic()
        return {jid: now - began for jid, began in self.waiting.items()}

    def forget(self):
        """Empty the chat log, the waits and the choices, for a new conversation."""
        self.chat_log.clear()
        self.waiting.clear()
        self.choices = []

    class _Chat(CyclicBehaviour):
        """The User's chat. say() sends through it, since in SPADE only a
        behaviour can send, and it keeps each reply in chat_log."""

        async def run(self):
            message = await self.receive(timeout=1)
            if message is None:
                return
            sender = str(message.sender)
            self.agent.chat_log.append((sender, str(message.to), message.body))
            self.agent.logger.info("[reply] from %s: %s", message.sender, message.body)
            # The wait for this agent is over. If it passed the message on, the wait for those agents begins.
            self.agent.waiting.pop(sender, None)
            for jid in json.loads(message.get_metadata("passed_on") or "[]"):
                self.agent.waiting[jid] = time.monotonic()
            # A clarification question comes with the answers the operator can choose from.
            if message.get_metadata("choices"):
                self.agent.choices = json.loads(message.get_metadata("choices"))
