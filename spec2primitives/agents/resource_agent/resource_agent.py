"""A resource's agent: it holds the resource's own list of resource primitives.

The list is read from the resource's primitives.json in spec2primitives/resources/.
The agent never changes that file.
"""

import json

from spec2primitives.agents.shared_information.llm_agent import LlmAgent


class ResourceAgent(LlmAgent):
    """An agent that speaks for one resource and knows its primitives."""

    def __init__(self, jid, password, *, name, primitives_file, instructions=""):
        super().__init__(jid, password, name=name, instructions=instructions)
        with open(primitives_file, encoding="utf-8") as file:
            self.description = json.load(file)

    def primitive_names(self):
        """Return the names of this resource's primitives, in the file's order."""
        return [primitive["name"] for primitive in self.description["primitives"]]

    def describe(self):
        """The resource's primitives: its answer to a chat message until the LLM is added."""
        return "primitives: " + ", ".join(self.primitive_names())

    def information(self):
        """Everything in the resource's primitives.json, as text for its LLM."""
        return json.dumps(self.description, indent=2)

    async def setup(self):
        """Report ready, as every agent does, then list the primitives."""
        await super().setup()
        self.logger.info(self.describe())
