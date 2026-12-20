"""Code step 10 check: every agent registers with the central controller agent (CCA).

First, without the LLM: the CCA's directory has a line for each
agent that has an LLM. Then one question, "Which agents are running?", whose
reply must name each of them.

Run from the repository folder:  .venv/bin/python -m tests.check_cca
It makes one small paid LLM call.
"""

import asyncio
import logging
import sys

from spec2primitives import ui_main
from spec2primitives.agents.central_controller.central_controller_agent import CentralControllerAgent
from spec2primitives.agents.shared_information.user import User


async def check():
    await ui_main.start_agents()
    user = next(agent for agent in ui_main.agents if isinstance(agent, User))
    cca = next(agent for agent in ui_main.agents if isinstance(agent, CentralControllerAgent))
    expected = {agent.agent_name for agent in ui_main.agents if agent is not user}

    await asyncio.sleep(2)  # the registrations arrive
    registered = set(cca.directory)
    await user.say(str(cca.jid), "Which agents are running?")
    for _ in range(60):  # wait up to 60 seconds for the LLM's answer
        replies = [text for sender, receiver, text in user.chat_log if sender == str(cca.jid)]
        if replies:
            break
        await asyncio.sleep(1)
    await ui_main.stop_agents()

    reply = replies[0] if replies else ""
    print("registered:", ", ".join(sorted(registered)) or "none")
    print("not registered:", ", ".join(sorted(expected - registered)) or "none")
    print("reply:", reply or "none")
    print("not named in the reply:", ", ".join(sorted(name for name in expected if name not in reply)) or "none")
    return registered == expected and all(name in reply for name in expected)


logging.basicConfig(level=logging.INFO, format="%(name)s: %(message)s")
sys.exit(0 if asyncio.run(check()) else 1)
