"""Agent initialization: creates the agents from the files in spec2primitives/initialization/.

Each file holds one or more agents, keyed by the agent's name. The "type" of
each agent says which class it is made from. The User agent has no file; it is
created by create_user(), as in the old package. The central controller agent
(CCA) has none either; it is created by create_cca().
"""

import json
from pathlib import Path

from spec2primitives.agents.central_controller.central_controller_agent import CentralControllerAgent
from spec2primitives.agents.intelligent_product.product_agent import ProductAgent
from spec2primitives.agents.resource_agent.robot_agent import RobotAgent
from spec2primitives.agents.shared_information.llm_agent import CCA_JID
from spec2primitives.agents.shared_information.user import User


def get_init_files(folder):
    """Return the JSON files in one folder of initialization/, in name order."""
    return sorted(Path(folder).glob("*.json"))


def create_user():
    """Create the User agent, the human operator's agent."""
    return User("user@localhost", "none")


def create_cca():
    """Create the central controller agent (CCA), which every other agent registers with."""
    return CentralControllerAgent(CCA_JID, "none")


def create_resource_agents(resource_init_list):
    """Create one agent for each resource in the given files."""
    agents = []
    for init_file in resource_init_list:
        with open(init_file, encoding="utf-8") as file:
            setups = json.load(file)
        for name, setup in setups.items():
            if setup["type"] == "robot":
                agent = RobotAgent(setup["jid"], setup["password"], name=name, primitives_file=setup["primitives_file"])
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
                agent = ProductAgent(setup["jid"], setup["password"], name=name, product_folder=setup["product_folder"])
            else:
                raise ValueError(f"Unknown product type {setup['type']!r} for {name} in {init_file}")
            agents.append(agent)
    return agents
