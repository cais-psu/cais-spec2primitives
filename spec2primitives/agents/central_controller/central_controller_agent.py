"""The central controller agent (CCA): it speaks for the system as a whole.

It holds the directory: one line for every agent that is running, which each
agent sends when it starts. It holds no product's and no resource's
information, so a question about one of them has to go to that agent. It does
not check or decide anything yet.
"""

from spade.behaviour import CyclicBehaviour
from spade.template import Template

from spec2primitives.agents.shared_information.llm_agent import LlmAgent

INSTRUCTIONS = (
    "You are the central controller agent (CCA). You speak for the system as a whole. "
    "The information below is the directory: "
    "one line for each agent that is running, with what it says about itself."
)


class CentralControllerAgent(LlmAgent):
    """The agent that knows which agents are running."""

    def __init__(self, jid, password, *, name="cca", instructions=INSTRUCTIONS):
        super().__init__(jid, password, name=name, instructions=instructions)
        self.directory = {}  # an agent's name -> its line in the directory

    def describe(self):
        return "central controller agent: speaks for the system as a whole; knows which agents are running"

    def information(self):
        return "\n".join(self.directory.values())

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
            self.agent.logger.info("[registered] %s", name)
