"""A product's agent, such as the agent of NIST Task Board #1.

It knows its product's folder in spec2primitives/products/: the manuals,
and the CAD files once they are added. The manuals are its documents, which
its LLM reads with each message. Reading the CAD files is a later step.
"""

from pathlib import Path

from spec2primitives.agents.shared_information.llm_agent import LlmAgent


class ProductAgent(LlmAgent):
    """An agent that speaks for one product and knows its files."""

    def __init__(self, jid, password, *, name, product_folder, instructions=""):
        super().__init__(jid, password, name=name, instructions=instructions, documents_folder=product_folder)
        self.product_folder = Path(product_folder)
        if not self.product_folder.is_dir():
            raise FileNotFoundError(f"No product folder at {self.product_folder}")

    def manuals(self):
        """Return the names of the PDF files in the product's folder."""
        return [path.name for path in self.documents]

    def cad_files(self):
        """Return the names of the files in the product's cad/ folder."""
        return sorted(path.name for path in self.product_folder.glob("cad/*"))

    def describe(self):
        """The product's files: its answer to a chat message until the LLM is added."""
        manuals = ", ".join(self.manuals()) or "none"
        cad_files = ", ".join(self.cad_files()) or "none yet"
        return f"manuals: {manuals}; cad files: {cad_files}"

    async def setup(self):
        """Report ready, as every agent does, then list the product's files."""
        await super().setup()
        self.logger.info(self.describe())
