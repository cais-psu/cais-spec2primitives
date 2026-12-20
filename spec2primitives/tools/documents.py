"""Documents: the PDF files an agent gives to its LLM.

Common to every agent and part of none. An agent names the folder its
documents are in. pdf_files() finds them, and as_base64() writes one as text,
which is how a file travels inside a message to an LLM.
"""

import base64
from pathlib import Path


def pdf_files(folder):
    """Return the PDF files in a folder, in name order."""
    return sorted(Path(folder).glob("*.pdf"))


def as_base64(path):
    """Return a file's bytes written as base64 text."""
    return base64.b64encode(path.read_bytes()).decode()
