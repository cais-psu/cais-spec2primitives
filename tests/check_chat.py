"""Code step 5c check: the User agent sends one "chat" message to every other
agent, and every one of them must answer with a "chat_reply".

Run from the repository folder:  .venv/bin/python -m tests.check_chat
It starts the XMPP server and the agents as the page does, without the page.
"""

import asyncio
import logging
import sys

from spec2primitives import ui_main
from spec2primitives.agents.shared_information.user import User


async def check():
    await ui_main.start_agents()
    user = next(agent for agent in ui_main.agents if isinstance(agent, User))
    others = [agent for agent in ui_main.agents if agent is not user]

    for agent in others:
        await user.say(str(agent.jid), "Who are you?")
    await asyncio.sleep(2)
    await ui_main.stop_agents()

    expected = {str(agent.jid) for agent in others}
    replied = {sender for sender, receiver, text in user.chat_log if sender != str(user.jid)}
    print(f"{len(replied & expected)} of {len(expected)} agents replied")
    print("no reply from:", ", ".join(sorted(expected - replied)) or "none")
    return replied == expected


logging.basicConfig(level=logging.INFO, format="%(name)s: %(message)s")
sys.exit(0 if asyncio.run(check()) else 1)
