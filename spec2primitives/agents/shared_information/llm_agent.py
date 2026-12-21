"""The SPADE agent that every other agent in this framework builds on.

It has a name and instructions, and its LLM is called in one place: ask_llm().
With each message the LLM is given the agent's information() as text, its
documents as PDF files, and the conversation so far (self.conversation).

When it starts, it registers with the central controller agent (CCA), so that
the system knows it is running. The CCA sends every agent the directory, so
each agent knows who is running.

How an agent communicates is in agents/communication/, one file for each way:
with the operator (human_to_agent.py), with itself (self_communication.py),
with another agent (agent_to_agent.py) and with several agents at once
(agent_to_multiple_agents.py).
"""

import json
import logging

from anthropic import AnthropicError, AsyncAnthropic
from dotenv import load_dotenv
from spade.agent import Agent
from spade.behaviour import CyclicBehaviour, OneShotBehaviour
from spade.message import Message
from spade.template import Template

from spec2primitives.agents.communication.agent_to_agent import ASK_TOOL, AgentToAgent
from spec2primitives.agents.communication.agent_to_multiple_agents import AgentToMultipleAgents
from spec2primitives.agents.communication.human_to_agent import HumanToAgent
from spec2primitives.agents.communication.self_communication import SelfCommunication
from spec2primitives.agents.prompts import ASK_RULE, NO_MORE_ASKS, RULES
from spec2primitives.settings import CCA_JID, LLM_EFFORT, LLM_MODEL, MAX_ASKS, MAX_TOKENS
from spec2primitives.tools.documents import as_base64, pdf_files

load_dotenv()  # reads the keys in the repository's .env file into the environment
llm = AsyncAnthropic()  # takes ANTHROPIC_API_KEY from the environment


class LlmAgent(HumanToAgent, SelfCommunication, AgentToAgent, AgentToMultipleAgents, Agent):
    """A SPADE agent with a name and the instructions for its LLM.

    How it communicates comes from HumanToAgent, SelfCommunication, AgentToAgent and AgentToMultipleAgents.
    """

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
        settings = {"model": LLM_MODEL, "max_tokens": MAX_TOKENS, "output_config": {"effort": LLM_EFFORT}}
        if form:
            settings["output_config"]["format"] = form
        others = [line for name, line in self.directory.items() if name != self.agent_name]
        if may_ask and others:
            instructions += f"\n{ASK_RULE}\nThe other agents:\n" + "\n".join(others)
            settings["tools"] = [ASK_TOOL]

        content = [
            {"type": "document", "source": {"type": "base64", "media_type": "application/pdf", "data": as_base64(path)}}
            for path in self.documents
        ]
        content.append({"type": "text", "text": text})
        messages = (self.conversation if memory else []) + [{"role": "user", "content": content}]

        asks = 0
        while True:
            response = await llm.messages.create(system=instructions, messages=messages, **settings)
            requests = [block for block in response.content if block.type == "tool_use"]
            if not requests:
                break
            # The LLM asked other agents. Its requests go back to it unchanged, then the answer to each.
            messages.append({"role": "assistant", "content": response.content})
            answers = []
            for request in requests:
                answer = await self.ask_by_name(request.input["agent"], request.input["question"])
                answers.append({"type": "tool_result", "tool_use_id": request.id, "content": answer})
            asks += 1
            if asks == MAX_ASKS:
                # The limit is reached. The LLM is stopped from asking again, and told so, so that it answers now.
                settings["tool_choice"] = {"type": "none"}
                answers.append({"type": "text", "text": NO_MORE_ASKS})
            messages.append({"role": "user", "content": answers})

        self.logger.info("[llm] answered by %s", response.model)
        if response.stop_reason != "end_turn":
            # The LLM declined ("refusal") or ran out of room ("max_tokens"). Handled like a call that failed.
            raise AnthropicError(f"the LLM stopped without a full answer: {response.stop_reason}")
        answer = "".join(block.text for block in response.content if block.type == "text")  # its thinking is left out
        if memory:
            self.remember(text, answer)
        return answer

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

    class DirectoryInbox(CyclicBehaviour):
        """Keeps the directory the CCA sends: who is running, and the address of each."""

        async def run(self):
            message = await self.receive(timeout=1)
            if message is None:
                return
            self.agent.directory, self.agent.addresses = json.loads(message.body)
