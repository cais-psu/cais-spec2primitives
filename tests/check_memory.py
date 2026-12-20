"""Code step 11 check: an agent remembers its conversation.

Two messages to ur5e. The second, "And of the tool?", can only be answered
with the first in mind. Then forget() empties the memory.

Run from the repository folder:  .venv/bin/python -m tests.check_memory
It makes two small paid LLM calls.
"""

import asyncio
import logging
import sys

from spec2primitives import ui_main
from spec2primitives.agents.shared_information.user import User


async def ask(user, agent, text):
    """Send text to the agent and return its reply, or "" after 60 seconds without one."""
    await user.say(str(agent.jid), text)
    sent = len(user.chat_log)
    for _ in range(60):
        if len(user.chat_log) > sent:
            return user.chat_log[-1][2]
        await asyncio.sleep(1)
    return ""


async def check():
    await ui_main.start_agents()
    user = next(agent for agent in ui_main.agents if isinstance(agent, User))
    ur5e = next(agent for agent in ui_main.agents if agent.agent_name == "ur5e")

    first = await ask(user, ur5e, "What is the joint speed?")
    second = await ask(user, ur5e, "And of the tool?")
    remembered = len(ur5e.conversation)
    ur5e.forget()
    await ui_main.stop_agents()

    print("first reply:", first or "none")
    print("second reply:", second or "none")
    print("entries remembered after two messages:", remembered)
    print("entries after forget():", len(ur5e.conversation))
    return "1 m/s" in second and remembered == 4 and ur5e.conversation == []


logging.basicConfig(level=logging.INFO, format="%(name)s: %(message)s")
sys.exit(0 if asyncio.run(check()) else 1)
