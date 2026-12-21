"""Code step 32 check: one agent asks several agents at once and gathers their answers.

The product agent asks both robots for their reach.
1. Each answer is under the name of the robot that gave it: 850 mm for ur5e, 700 mm for xarm6.
2. Both robots had the question before either had answered, so they were asked at the same time.
3. An agent that is not in the directory has a line that says so in place of an answer (no LLM call).

Run from the repository folder:  .venv/bin/python -m tests.check_ask_agents
It makes two small paid LLM calls.
"""

import asyncio
import logging
import sys

from spec2primitives import ui_main


class LogLines(logging.Handler):
    """Keeps every log line, in the order they were written."""

    def __init__(self):
        super().__init__()
        self.lines = []

    def emit(self, record):
        self.lines.append(f"{record.name}: {record.getMessage()}")


async def check(log):
    await ui_main.start_agents()
    product = next(agent for agent in ui_main.agents if agent.agent_name == "nist_task_board_1")
    await asyncio.sleep(2)  # the registrations and the directory arrive

    answers = await product.ask_agents(["ur5e", "xarm6"], "What is your reach?")
    nobody = await product.ask_agents(["nobody"], "What is your reach?")
    await ui_main.stop_agents()

    received = [number for number, line in enumerate(log.lines) if "[question] from" in line]
    answered = [number for number, line in enumerate(log.lines) if "[llm] answered" in line]
    results = {
        "1. each answer is under the name of the robot that gave it": "850" in answers["ur5e"] and "700" in answers["xarm6"],
        "2. both robots had the question before either had answered": len(received) == 2 and max(received) < min(answered),
        "3. an agent that is not in the directory has a line that says so": nobody == {"nobody": "There is no other agent named nobody."},
    }
    for name, answer in {**answers, **nobody}.items():
        print(f"  {name}: {answer}")
    for name, passed in results.items():
        print("passed" if passed else "FAILED", "-", name)
    return all(results.values())


log = LogLines()
logging.basicConfig(level=logging.INFO, format="%(name)s: %(message)s")
logging.getLogger().addHandler(log)
sys.exit(0 if asyncio.run(check(log)) else 1)
