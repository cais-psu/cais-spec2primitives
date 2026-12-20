"""Code step 12 check: the CCA decides who answers the operator.

Four messages, all sent to the CCA:
1. "Which agents are running?"   the CCA answers itself.
2. "What is the joint range?"    two robots fit, so the CCA asks which one,
                                 and offers the answers ur5e, xarm6 and both.
3. "both"                        the question of message 2 goes to both robots.
4. "To what length are the prismatic pegs cut?"   goes to the product agent.

Run from the repository folder:  .venv/bin/python -m tests.check_auto
It makes seven paid LLM calls; the last one sends the manual.
"""

import asyncio
import logging
import sys

from spec2primitives import ui_main
from spec2primitives.agents.shared_information.llm_agent import CCA_JID
from spec2primitives.agents.shared_information.user import User


async def say(user, text, wait_for):
    """Send text to the CCA. Return the replies by agent name, once every agent in wait_for has replied or 90 seconds have passed."""
    names = {str(agent.jid): agent.agent_name for agent in ui_main.agents}
    await user.say(CCA_JID, text)
    sent = len(user.chat_log)
    for _ in range(90):
        replies = {names[sender]: body for sender, receiver, body in user.chat_log[sent:]}
        if wait_for <= set(replies):
            break
        await asyncio.sleep(1)
    await asyncio.sleep(2)  # a reply from an agent that should have stayed silent would arrive now
    return {names[sender]: body for sender, receiver, body in user.chat_log[sent:]}


async def check():
    await ui_main.start_agents()
    user = next(agent for agent in ui_main.agents if isinstance(agent, User))
    await asyncio.sleep(2)  # the registrations arrive

    running = await say(user, "Which agents are running?", {"cca"})
    question = await say(user, "What is the joint range?", {"cca"})
    offered = list(user.choices)  # the answers that came with the CCA's question, for the page's buttons
    both = await say(user, "both", {"cca", "ur5e", "xarm6"})
    left = list(user.choices)
    pegs = await say(user, "To what length are the prismatic pegs cut?", {"cca", "nist_task_board_1"})
    await ui_main.stop_agents()

    results = {
        "1. the CCA answers itself": set(running) == {"cca"} and "xarm6" in running["cca"],
        "2. the CCA asks which robot": set(question) == {"cca"} and "ur5e" in question["cca"] and "xarm6" in question["cca"],
        "2. the choices are ur5e, xarm6 and both": sorted(offered) == ["both", "ur5e", "xarm6"],
        "3. both robots answer": set(both) == {"cca", "ur5e", "xarm6"} and "360" in both["ur5e"] and "360" in both["xarm6"],
        "3. no choices are left after the answer": left == [],
        "4. the product agent answers": set(pegs) == {"cca", "nist_task_board_1"} and "50" in pegs["nist_task_board_1"],
    }
    for replies in (running, question, both, pegs):
        for name, body in replies.items():
            print(f"  {name}: {body}")
        print()
    for name, passed in results.items():
        print("passed" if passed else "FAILED", "-", name)
    return all(results.values())


logging.basicConfig(level=logging.INFO, format="%(name)s: %(message)s")
sys.exit(0 if asyncio.run(check()) else 1)
