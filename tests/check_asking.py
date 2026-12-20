"""Code step 13b check: an agent's LLM asks another agent when it needs that agent's fact.

1. Every agent with an LLM has the directory that the CCA sends.
2. An LLM cannot ask an agent that is not in the directory (a plain check, no LLM call).
3. "Which robot reaches further?" goes to the CCA, which passes it on to one robot.
   That robot asks the other for its reach, and its reply gives both: 850 mm and 700 mm.

Run from the repository folder:  .venv/bin/python -m tests.check_asking
It makes about four small paid LLM calls.
"""

import asyncio
import logging
import sys

from spec2primitives import ui_main
from spec2primitives.agents.shared_information.llm_agent import CCA_JID
from spec2primitives.agents.shared_information.user import User


async def check():
    await ui_main.start_agents()
    user = next(agent for agent in ui_main.agents if isinstance(agent, User))
    with_llm = [agent for agent in ui_main.agents if agent is not user]
    ur5e = next(agent for agent in with_llm if agent.agent_name == "ur5e")
    names = {str(agent.jid): agent.agent_name for agent in ui_main.agents}
    await asyncio.sleep(2)  # the registrations and the directory arrive

    expected = {agent.agent_name for agent in with_llm}
    without_directory = [agent.agent_name for agent in with_llm if set(agent.directory) != expected]
    refused = await ur5e.ask_by_name("nobody", "What is your reach?")

    await user.say(CCA_JID, "Which robot reaches further?")
    sent = len(user.chat_log)
    for _ in range(120):  # wait up to two minutes for the CCA's note and one robot's answer
        if len(user.chat_log) >= sent + 2:
            break
        await asyncio.sleep(1)
    await asyncio.sleep(3)  # a second robot's answer, which should not come, would arrive now
    replies = [(names[sender], body) for sender, receiver, body in user.chat_log[sent:]]
    await ui_main.stop_agents()

    robots = [(name, body) for name, body in replies if name != "cca"]
    results = {
        "1. every agent has the directory": not without_directory,
        "2. an agent that is not in the directory cannot be asked": refused == "There is no other agent named nobody.",
        "3. one robot answers, with both reaches": len(robots) == 1 and "850" in robots[0][1] and "700" in robots[0][1],
    }
    print("agents without the directory:", ", ".join(without_directory) or "none")
    print("asking nobody:", refused)
    for name, body in replies:
        print(f"  {name}: {body}")
    for name, passed in results.items():
        print("passed" if passed else "FAILED", "-", name)
    return all(results.values())


logging.basicConfig(level=logging.INFO, format="%(name)s: %(message)s")
sys.exit(0 if asyncio.run(check()) else 1)
