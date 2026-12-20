"""Code step 7 check: the product agent's LLM reads the manual.

The User agent asks nist_task_board_1 a question whose answer is only in
NIST_assembly_instructions.pdf, which says: "Prismatic pegs will come in bar
stock lengths of 300 mm. Cut to 50 mm segments." The reply must contain "50".

Run from the repository folder:  .venv/bin/python -m tests.check_manual
It makes one paid LLM call.
"""

import asyncio
import logging
import sys

from spec2primitives import ui_main
from spec2primitives.agents.intelligent_product.product_agent import ProductAgent
from spec2primitives.agents.shared_information.user import User

QUESTION = "To what length are the prismatic pegs cut?"
EXPECTED = "50"


async def check():
    await ui_main.start_agents()
    user = next(agent for agent in ui_main.agents if isinstance(agent, User))
    product = next(agent for agent in ui_main.agents if isinstance(agent, ProductAgent))

    await user.say(str(product.jid), QUESTION)
    for _ in range(120):  # wait up to 120 seconds: the LLM reads the whole manual
        replies = [text for sender, receiver, text in user.chat_log if sender == str(product.jid)]
        if replies:
            break
        await asyncio.sleep(1)
    await ui_main.stop_agents()

    print("reply:", replies[0] if replies else "none")
    return bool(replies) and EXPECTED in replies[0]


logging.basicConfig(level=logging.INFO, format="%(name)s: %(message)s")
sys.exit(0 if asyncio.run(check()) else 1)
