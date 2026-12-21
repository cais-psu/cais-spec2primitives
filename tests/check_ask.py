"""Code step 13a check: one agent asks another and gets its answer.

ur5e asks xarm6 for its reach, which only xarm6 knows. Neither agent remembers
the exchange. Then ur5e asks an agent that is not there and gets no answer.

Run from the repository folder:  .venv/bin/python -m tests.check_ask
It makes one small paid LLM call.
"""

import asyncio
import logging
import sys

from spec2primitives import ui_main
from spec2primitives.agents.communication import agent_to_agent


async def check():
    await ui_main.start_agents()
    ur5e = next(agent for agent in ui_main.agents if agent.agent_name == "ur5e")
    xarm6 = next(agent for agent in ui_main.agents if agent.agent_name == "xarm6")

    answer = await ur5e.ask_agent(str(xarm6.jid), "What is your reach?")
    remembered = len(ur5e.conversation) + len(xarm6.conversation)
    agent_to_agent.ANSWER_WAIT = 3  # do not wait a minute for an agent that is not there
    nobody = await ur5e.ask_agent("nobody@localhost", "What is your reach?")
    await ui_main.stop_agents()

    print("xarm6 answered:", answer)
    print("entries remembered by the two agents:", remembered)
    print("answer from an agent that is not there:", nobody)
    return answer is not None and "700" in answer and remembered == 0 and nobody is None


logging.basicConfig(level=logging.INFO, format="%(name)s: %(message)s")
sys.exit(0 if asyncio.run(check()) else 1)
