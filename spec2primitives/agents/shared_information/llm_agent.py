"""The SPADE agent that every other agent in this framework builds on.

It has a name and instructions, reports when it is ready, and answers each
"chat" message with a "chat_reply". The answer comes from the LLM, which is
called in one place: ask_llm(). With each message the LLM is given the agent's
information() as text, its documents as PDF files, and the conversation so
far, which it remembers in self.conversation. When it starts, it registers
with the central controller agent (CCA), so that the system knows it is running.
"""

import logging

from dotenv import load_dotenv
from openai import AsyncOpenAI, OpenAIError
from spade.agent import Agent
from spade.behaviour import CyclicBehaviour, OneShotBehaviour
from spade.message import Message
from spade.template import Template

from spec2primitives.tools.documents import as_base64, pdf_files

LLM_MODEL = "gpt-6.1-terra"  # the one setting that chooses the model
CCA_JID = "cca@localhost"  # the central controller agent (CCA), which every agent registers with
MEMORY_LENGTH = 10  # how many exchanges (a message and its answer) an agent remembers

RULES = (
    "Answer only from the information below and the documents you are given. "
    "Use every name exactly as it is written there. "
    "If the answer is not there, say that it is missing. Do not guess."
)

load_dotenv()  # reads the keys in the repository's .env file into the environment
llm = AsyncOpenAI()  # takes OPENAI_API_KEY from the environment


class LlmAgent(Agent):
    """A SPADE agent with a name and the instructions for its LLM."""

    def __init__(self, jid, password, *, name, instructions="", documents_folder=None):
        super().__init__(jid, password)
        self.agent_name = name
        self.instructions = instructions
        self.documents = pdf_files(documents_folder) if documents_folder else []
        self.conversation = []  # the last messages and answers as text, oldest first
        self.logger = logging.getLogger(f"agent:{name}")

    def describe(self):
        """What this agent says about itself. Each kind of agent replaces this."""
        return f"I am {self.agent_name}."

    def information(self):
        """What this agent knows, as text for its LLM. An agent that knows more replaces this."""
        return self.describe()

    async def ask_llm(self, text):
        """The one place the LLM is called. Returns the LLM's answer to text."""
        instructions = (
            f"You are the agent of {self.agent_name} in a manufacturing system.\n"
            f"{RULES}\n"
            f"{self.instructions}\n"
            f"Information:\n{self.information()}"
        )
        content = [
            {"type": "input_file", "filename": path.name, "file_data": f"data:application/pdf;base64,{as_base64(path)}"}
            for path in self.documents
        ]
        content.append({"type": "input_text", "text": text})
        newest = {"role": "user", "content": content}
        response = await llm.responses.create(
            model=LLM_MODEL, instructions=instructions, input=self.conversation + [newest]
        )
        self.logger.info("[llm] answered by %s", response.model)
        self.remember(text, response.output_text)
        return response.output_text

    def remember(self, text, answer):
        """Keep one exchange as text, without the documents, and drop the oldest beyond MEMORY_LENGTH."""
        self.conversation.append({"role": "user", "content": text})
        self.conversation.append({"role": "assistant", "content": answer})
        del self.conversation[: -2 * MEMORY_LENGTH]

    def forget(self):
        """Empty the memory, for a new conversation."""
        self.conversation.clear()

    async def setup(self):
        """SPADE calls this once the agent has connected to the XMPP server."""
        self.add_behaviour(self.ChatInbox(), Template(metadata={"type": "chat"}))
        self.add_behaviour(self.Register())
        self.logger.info("[ready] %s", self.jid)

    class Register(OneShotBehaviour):
        """Tells the CCA, once, that this agent has started and what it says about itself."""

        async def run(self):
            message = Message(to=CCA_JID, body=self.agent.describe())
            message.set_metadata("type", "register")
            message.set_metadata("name", self.agent.agent_name)
            message.set_metadata("kind", type(self.agent).__name__)
            await self.send(message)

    class ChatInbox(CyclicBehaviour):
        """Answers each "chat" message, one at a time."""

        async def run(self):
            message = await self.receive(timeout=1)
            if message is None:
                return
            self.agent.logger.info("[chat] from %s: %s", message.sender, message.body)
            reply = message.make_reply()
            reply.set_metadata("type", "chat_reply")
            try:
                reply.body = await self.agent.ask_llm(message.body)
            except OpenAIError as error:
                # Tell the operator, so that a failed call is not a silence on the page.
                self.agent.logger.error("[llm] %s", error)
                reply.body = f"LLM error: {error}"
            await self.send(reply)
