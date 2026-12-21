"""The central controller agent (CCA): it speaks for the system as a whole.

It holds the directory: one line for every agent that is running, which each
agent sends when it starts. After each registration it sends the directory to
every agent, so that each one knows whom it can ask. It holds no product's and
no resource's information, so a question about one of them has to go to that agent.

The operator's messages come to the CCA first. For each one its LLM decides
who answers: the message is passed on to one or more agents, or the CCA
answers it itself, or the CCA asks the operator which agent is meant. An agent
that a message was passed on to answers the operator directly.

Its instructions, which tell its LLM how to decide, are not in this file. They
are a text file that its setup in initialization/ names.
"""

import json

from anthropic import AnthropicError
from spade.behaviour import CyclicBehaviour
from spade.message import Message
from spade.template import Template

from spec2primitives.agents.shared_information.llm_agent import LlmAgent


def decision_form(names):
    """The form of the LLM's decision. "agents" is who gets the message with "pass_on", and who fits with "ask".

    Only the names given can be written in "agents", so the LLM cannot write an address or a name that is not running.
    """
    return {
        "type": "json_schema",
        "schema": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["pass_on", "answer", "ask"]},
                "agents": {"type": "array", "items": {"type": "string", "enum": names} if names else {"type": "string"}},
                "text": {"type": "string"},
            },
            "required": ["action", "agents", "text"],
            "additionalProperties": False,
        },
    }


class CentralControllerAgent(LlmAgent):
    """The agent that knows which agents are running, and decides who answers the operator."""

    def __init__(self, jid, password, *, instructions, name="cca"):
        super().__init__(jid, password, name=name, instructions=instructions)

    def describe(self):
        return "central controller agent: speaks for the system as a whole; knows which agents are running"

    def information(self):
        return "\n".join(self.directory.values())

    async def decide(self, text):
        """Ask the LLM who answers text. Returns the decision: its "action", "agents" and "text"."""
        others = [name for name in self.addresses if name != self.agent_name]
        return json.loads(await self.ask_llm(text, form=decision_form(others)))

    async def setup(self):
        """Listen for registrations first, then start as every agent does, which registers this agent too."""
        self.add_behaviour(self.Registrations(), Template(metadata={"type": "register"}))
        await super().setup()

    class Registrations(CyclicBehaviour):
        """Writes each agent that registers into the directory."""

        async def run(self):
            message = await self.receive(timeout=1)
            if message is None:
                return
            name = message.get_metadata("name")
            kind = message.get_metadata("kind")
            self.agent.directory[name] = f"{name} ({kind}, {message.sender}): {message.body}"
            self.agent.addresses[name] = str(message.sender)
            self.agent.logger.info("[registered] %s", name)
            # Every agent gets the directory as it is now, so that it knows whom it can ask.
            for address in self.agent.addresses.values():
                if address != str(self.agent.jid):
                    update = Message(to=address, body=json.dumps([self.agent.directory, self.agent.addresses]))
                    update.set_metadata("type", "directory")
                    await self.send(update)

    class ChatInbox(CyclicBehaviour):
        """Takes the place of LlmAgent's ChatInbox: for each "chat" message, the CCA decides who answers."""

        async def run(self):
            message = await self.receive(timeout=1)
            if message is None:
                return
            self.agent.logger.info("[chat] from %s: %s", message.sender, message.body)
            reply = message.make_reply()
            reply.set_metadata("type", "chat_reply")
            try:
                decision = await self.agent.decide(message.body)
            except AnthropicError as error:
                self.agent.logger.error("[llm] %s", error)
                reply.body = f"LLM error: {error}"
                await self.send(reply)
                return
            self.agent.logger.info("[decision] %s", decision)

            names = decision["agents"]
            others = [name for name in self.agent.addresses if name != self.agent.agent_name]
            if decision["action"] != "pass_on":
                reply.body = decision["text"]  # the CCA's own answer, or its question to the operator
                if decision["action"] == "ask" and len(names) > 1 and all(name in others for name in names):
                    # The answers the operator can choose from: each agent that fits, and one word for all of them.
                    reply.set_metadata("choices", json.dumps(names + ["both" if len(names) == 2 else "all"]))
            elif not names or any(name not in others for name in names):
                # A plain check: a message is passed on only to agents that are in the directory.
                reply.body = f"I could not pass this on. Agents that are running: {', '.join(others)}."
            else:
                for name in names:
                    passed_on = Message(to=self.agent.addresses[name], body=decision["text"])
                    passed_on.set_metadata("type", "chat")
                    passed_on.set_metadata("reply_to", str(message.sender))
                    await self.send(passed_on)
                reply.body = f"Passed on to {', '.join(names)}."
                # The addresses too, so that the operator's side knows whose answers are still to come.
                reply.set_metadata("passed_on", json.dumps([self.agent.addresses[name] for name in names]))
            await self.send(reply)
