"""Code step 34 check: an agent asks itself, and gets what its own information says, as data.

The agent of the UR5e asks itself for its reach. Its description gives 850 mm, from its manual.
1. The answer is data in the form that was asked for: a value and its source.
2. The value and the source are the ones in the agent's own description.
3. Nothing of it is remembered as conversation.

The agent is not started, so this check needs no XMPP server and runs while the app is open.
Run from the repository folder:  .venv/bin/python -m tests.check_self
It makes one small paid LLM call.
"""

import asyncio
import json
import logging
import sys

from spec2primitives import agent_creator

QUESTION = "What is the reach? Give the value, and its source word for word."
FORM = {
    "type": "json_schema",
    "schema": {
        "type": "object",
        "properties": {"value": {"type": "string"}, "source": {"type": "string"}},
        "required": ["value", "source"],
        "additionalProperties": False,
    },
}


async def check():
    files = agent_creator.get_init_files("spec2primitives/initialization/resources/")
    robot = next(agent for agent in agent_creator.create_resource_agents(files) if agent.agent_name == "ur5e")
    reach = robot.description["facts"]["reach"]

    answer = await robot.ask_self(QUESTION, FORM)

    results = {
        "1. the answer is data in the form that was asked for": sorted(answer) == ["source", "value"],
        "2. the value and the source are the ones in its description": "850" in answer["value"] and reach["source"] in answer["source"],
        "3. nothing is remembered as conversation": not robot.conversation,
    }
    print(json.dumps(answer, indent=2))
    for name, passed in results.items():
        print("passed" if passed else "FAILED", "-", name)
    return all(results.values())


logging.basicConfig(level=logging.INFO, format="%(name)s: %(message)s")
sys.exit(0 if asyncio.run(check()) else 1)
