"""The SPADE agent that every other agent in this framework builds on.

It has a name and instructions, reports when it is ready, and answers each
"chat" message with a "chat_reply". The answer comes from the LLM, which is
called in one place: ask_llm(). With each message the LLM is given the agent's
information() as text, its documents as PDF files, and the conversation so
far, which it remembers in self.conversation. When it starts, it registers
with the central controller agent (CCA), so that the system knows it is running.

An agent can also ask another agent: ask_agent() sends a "question" and waits
for the "answer". A question is answered on its own: the conversation with the
operator is not used for it, and nothing of it is remembered.

The CCA sends every agent the directory, so each agent knows who is running.
While it answers the operator, an agent's LLM can ask the other agents through
one tool, ask_agent. An agent that is answering another agent's question
cannot ask further, so a question is passed on at most once.
"""

import json
import logging
import uuid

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
ANSWER_WAIT = 60  # how many seconds an agent waits for another agent's answer
MAX_ASKS = 3  # how many times an LLM can ask other agents before it has to answer

RULES = (
    "Answer only from the information below and the documents you are given. "
    "Use every name exactly as it is written there. "
    "If the answer is not there, say that it is missing. Do not guess."
)
ASK_RULE = (
    "A fact that another agent holds is not missing: ask that agent with the ask_agent tool, "
    "and say in your answer which agent each fact came from."
)

# The one tool an LLM is given: to ask another agent.
ASK_TOOL = {
    "type": "function",
    "name": "ask_agent",
    "description": "Ask another agent a question and get its answer.",
    "strict": True,
    "parameters": {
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
        self.directory = {}  # an agent's name -> its line in the directory; the CCA sends it
        self.addresses = {}  # an agent's name -> its address (jid); the CCA sends it
        self.logger = logging.getLogger(f"agent:{name}")

    def describe(self):
        """What this agent says about itself. Each kind of agent replaces this."""
        return f"I am {self.agent_name}."

    def information(self):
        """What this agent knows, as text for its LLM. An agent that knows more replaces this."""
        return self.describe()

    async def ask_llm(self, text, form=None, memory=True, may_ask=False):
        """The one place the LLM is called. Returns the LLM's answer to text.

        With a form, the answer is JSON text that fits the form. With memory=False,
        the conversation so far is not sent and this exchange is not remembered.
        With may_ask=True, the LLM can ask the other agents before it answers.
        """
        instructions = (
            f"You are the agent of {self.agent_name} in a manufacturing system.\n"
            f"{RULES}\n"
            f"{self.instructions}\n"
            f"Information:\n{self.information()}"
        )
        settings = {"model": LLM_MODEL}
        if form:
            settings["text"] = {"format": form}
        others = [line for name, line in self.directory.items() if name != self.agent_name]
        if may_ask and others:
            instructions += f"\n{ASK_RULE}\nThe other agents:\n" + "\n".join(others)
            settings["tools"] = [ASK_TOOL]

        content = [
            {"type": "input_file", "filename": path.name, "file_data": f"data:application/pdf;base64,{as_base64(path)}"}
            for path in self.documents
        ]
        content.append({"type": "input_text", "text": text})
        items = (self.conversation if memory else []) + [{"role": "user", "content": content}]

        asks = 0
        while True:
            response = await llm.responses.create(instructions=instructions, input=items, **settings)
            requests = [item for item in response.output if item.type == "function_call"]
            if not requests:
                break
            # The LLM asked other agents. Its requests go back to it, each with the answer it got.
            items += response.output
            for request in requests:
                asked = json.loads(request.arguments)
                answer = await self.ask_by_name(asked["agent"], asked["question"])
                items.append({"type": "function_call_output", "call_id": request.call_id, "output": answer})
            asks += 1
            if asks == MAX_ASKS:
                settings["tool_choice"] = "none"  # the limit is reached: the LLM has to answer now

        self.logger.info("[llm] answered by %s", response.model)
        if memory:
            self.remember(text, response.output_text)
        return response.output_text

    async def ask_by_name(self, name, question):
        """What the ask_agent tool does: ask the agent with this name. Returns its answer, as text for the LLM."""
        if name not in self.addresses or name == self.agent_name:
            # A plain check: an LLM can ask only an agent that is in the directory.
            return f"There is no other agent named {name}."
        answer = await self.ask_agent(self.addresses[name], question)
        return answer if answer is not None else f"{name} did not answer."

    def remember(self, text, answer):
        """Keep one exchange as text, without the documents, and drop the oldest beyond MEMORY_LENGTH."""
        self.conversation.append({"role": "user", "content": text})
        self.conversation.append({"role": "assistant", "content": answer})
        del self.conversation[: -2 * MEMORY_LENGTH]

    def forget(self):
        """Empty the memory, for a new conversation."""
        self.conversation.clear()

    async def ask_agent(self, jid, text):
        """Ask another agent a question. Returns its answer, or None if none came within ANSWER_WAIT seconds."""
        question = self.Question(jid, text)
        # Only the answer with this question's thread reaches the behaviour.
        self.add_behaviour(question, Template(thread=question.thread, metadata={"type": "answer"}))
        await question.join()
        return question.answer

    async def setup(self):
        """SPADE calls this once the agent has connected to the XMPP server."""
        self.add_behaviour(self.ChatInbox(), Template(metadata={"type": "chat"}))
        self.add_behaviour(self.QuestionInbox(), Template(metadata={"type": "question"}))
        self.add_behaviour(self.DirectoryInbox(), Template(sender=CCA_JID, metadata={"type": "directory"}))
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
            if message.get_metadata("reply_to"):
                # The CCA passed this message on: the answer goes to the one who asked.
                reply.to = message.get_metadata("reply_to")
            try:
                reply.body = await self.agent.ask_llm(message.body, may_ask=True)
            except OpenAIError as error:
                # Tell the operator, so that a failed call is not a silence on the page.
                self.agent.logger.error("[llm] %s", error)
                reply.body = f"LLM error: {error}"
            await self.send(reply)

    class DirectoryInbox(CyclicBehaviour):
        """Keeps the directory the CCA sends: who is running, and the address of each."""

        async def run(self):
            message = await self.receive(timeout=1)
            if message is None:
                return
            self.agent.directory, self.agent.addresses = json.loads(message.body)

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
            try:
                reply.body = await self.agent.ask_llm(message.body, memory=False)
            except OpenAIError as error:
                self.agent.logger.error("[llm] %s", error)
                reply.body = f"LLM error: {error}"
            await self.send(reply)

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
            await self.send(message)
            self.agent.logger.info("[ask] to %s: %s", self.jid, self.text)
            reply = await self.receive(timeout=ANSWER_WAIT)
            if reply is not None:
                self.answer = reply.body
