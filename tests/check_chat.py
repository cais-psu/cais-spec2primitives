"""Code step 5c check: the User agent sends one "chat" message to every other
agent, and every one of them must answer with a "chat_reply".

Run from the repository folder:  .venv/bin/python -m tests.check_chat
It starts the XMPP server and the agents as the page does, without the page.
From code step 6 every answer is one call to the LLM, so the check needs the
API key in .env and waits for the answers.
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
    expected = {str(agent.jid) for agent in others}

    for agent in others:
        await user.say(str(agent.jid), "Who are you?")
    for _ in range(60):  # wait up to 60 seconds for the LLM's answers
        replies = {sender: text for sender, receiver, text in user.chat_log if sender != str(user.jid)}
        if set(replies) == expected:
            break
        await asyncio.sleep(1)
    await ui_main.stop_agents()

    failed = sorted(sender for sender, text in replies.items() if text.startswith("LLM error"))
    print(f"{len(set(replies) & expected)} of {len(expected)} agents replied")
    print("no reply from:", ", ".join(sorted(expected - set(replies))) or "none")
    print("LLM error from:", ", ".join(failed) or "none")
    return set(replies) == expected and not failed


logging.basicConfig(level=logging.INFO, format="%(name)s: %(message)s")
sys.exit(0 if asyncio.run(check()) else 1)
