"""Agent initialization: creates the agents from the files in spec2primitives/initialization/.

Each file holds one or more agents, keyed by the agent's name. The "type" of
each agent says which class it is made from, and its "instructions_file" names
the text file with its instructions: its role, as text for its LLM. The User agent has no file; it is
created by create_user(), as in the old package. The central controller agent
(CCA) has one file, cca.json, which names the text file with its instructions.
"""

import json
from pathlib import Path

from spec2primitives.agents.central_controller.central_controller_agent import CentralControllerAgent
from spec2primitives.agents.intelligent_product.product_agent import ProductAgent
from spec2primitives.agents.resource_agent.robot_agent import RobotAgent
from spec2primitives.agents.shared_information.user import User
from spec2primitives.settings import CCA_JID


def get_init_files(folder):
    """Return the JSON files in one folder of initialization/ and in its subfolders, in path order."""
    return sorted(Path(folder).rglob("*.json"))


def read_instructions(setup):
    """Return an agent's instructions: the text of the file its setup names."""
    return Path(setup["instructions_file"]).read_text(encoding="utf-8").strip()


def create_user():
    """Create the User agent, the human operator's agent."""
    return User("user@localhost", "none")


def create_cca(cca_init_file):
    """Create the central controller agent (CCA), which every other agent registers with.

    Its file names the text file with its instructions. Its address is not in its
    file: it is CCA_JID in settings.py, because every agent needs it to register.
    """
    with open(cca_init_file, encoding="utf-8") as file:
        setup = json.load(file)["cca"]
    return CentralControllerAgent(CCA_JID, setup["password"], instructions=read_instructions(setup))


def create_resource_agents(resource_init_list):
    """Create one agent for each resource in the given files."""
    agents = []
    for init_file in resource_init_list:
        with open(init_file, encoding="utf-8") as file:
            setups = json.load(file)
        for name, setup in setups.items():
            if setup["type"] == "robot":
                agent = RobotAgent(
                    setup["jid"], setup["password"], name=name,
                    primitives_file=setup["primitives_file"], instructions=read_instructions(setup),
                )
            else:
                raise ValueError(f"Unknown resource type {setup['type']!r} for {name} in {init_file}")
            agents.append(agent)
    return agents


def create_product_agents(product_init_list):
    """Create one agent for each product in the given files."""
    agents = []
    for init_file in product_init_list:
        with open(init_file, encoding="utf-8") as file:
            setups = json.load(file)
        for name, setup in setups.items():
            if setup["type"] == "product":
                agent = ProductAgent(
                    setup["jid"], setup["password"], name=name,
                    product_folder=setup["product_folder"], instructions=read_instructions(setup),
                )
            else:
                raise ValueError(f"Unknown product type {setup['type']!r} for {name} in {init_file}")
            agents.append(agent)
    return agents
