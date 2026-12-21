"""Agent-to-agent communication: one agent asks another and waits for its answer.

The question leaves as a "question", with the asking agent's name, and the
answer comes back as an "answer" with the same thread. A question is answered on its own: the conversation with
the operator is not used for it, and nothing of it is remembered. An agent that
is answering a question cannot ask further, so a question is passed on at most
once. LlmAgent builds on AgentToAgent, so every agent has this part.
"""

import uuid

from anthropic import AnthropicError
from spade.behaviour import CyclicBehaviour, OneShotBehaviour
from spade.message import Message
from spade.template import Template

from spec2primitives.agents.prompts import QUESTION_FROM_AGENT
from spec2primitives.settings import ANSWER_WAIT

# The one tool an LLM is given: to ask another agent.
ASK_TOOL = {
    "name": "ask_agent",
    "description": "Ask another agent a question and get its answer.",
    "strict": True,
    "input_schema": {
        "type": "object",
        "properties": {
            "agent": {"type": "string", "description": "The agent's name, exactly as in the list of the other agents."},
            "question": {
                "type": "string",
                "description": "The question, complete in itself. The other agent does not see this conversation.",
            },
        },
        "required": ["agent", "question"],
        "additionalProperties": False,
    },
}


class AgentToAgent:
    """The part of an agent that asks another agent, and answers one."""

    async def ask_agent(self, jid, text):
        """Ask another agent a question. Returns its answer, or None if none came within ANSWER_WAIT seconds."""
        question = self.Question(jid, text)
        # Only the answer with this question's thread reaches the behaviour.
        self.add_behaviour(question, Template(thread=question.thread, metadata={"type": "answer"}))
        await question.join()
        return question.answer

    async def ask_by_name(self, name, question):
        """What the ask_agent tool does: ask the agent with this name. Returns its answer, as text for the LLM."""
        if name not in self.addresses or name == self.agent_name:
            # A plain check: an LLM can ask only an agent that is in the directory.
            return f"There is no other agent named {name}."
        answer = await self.ask_agent(self.addresses[name], question)
        return answer if answer is not None else f"{name} did not answer."

    class Question(OneShotBehaviour):
        """Sends one "question" to another agent and waits for the "answer" with the same thread."""

        def __init__(self, jid, text):
            super().__init__()
            self.jid = jid
            self.text = text
            self.thread = uuid.uuid4().hex  # a new mark for each question, which its answer carries too
            self.answer = None

        async def run(self):
            message = Message(to=self.jid, body=self.text, thread=self.thread)
            message.set_metadata("type", "question")
            message.set_metadata("name", self.agent.agent_name)  # so that the other agent knows who asks
            await self.send(message)
            self.agent.logger.info("[ask] to %s: %s", self.jid, self.text)
            reply = await self.receive(timeout=ANSWER_WAIT)
            if reply is not None:
                self.answer = reply.body

    class QuestionInbox(CyclicBehaviour):
        """Answers each "question" from another agent, one at a time and each on its own.

        It answers without asking other agents, so a question is passed on at most once.
        """

        async def run(self):
            message = await self.receive(timeout=1)
            if message is None:
                return
            self.agent.logger.info("[question] from %s: %s", message.sender, message.body)
            reply = message.make_reply()  # keeps the thread, which the asking agent waits on
            reply.set_metadata("type", "answer")
            asker = message.get_metadata("name")
            text = QUESTION_FROM_AGENT.format(asker=asker, question=message.body, name=self.agent.agent_name)
            try:
                reply.body = await self.agent.ask_llm(text, memory=False)
            except AnthropicError as error:
                self.agent.logger.error("[llm] %s", error)
                reply.body = f"LLM error: {error}"
            await self.send(reply)
