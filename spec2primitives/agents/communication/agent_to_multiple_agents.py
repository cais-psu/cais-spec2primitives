"""Agent-to-multiple-agents communication: one agent puts a question to several agents and gathers their answers.

The same question goes to every agent named, all at the same time. Each of
them answers it as it answers any agent's question (agent_to_agent.py). The
answers come back together, each under the name of the agent that gave it.
LlmAgent builds on AgentToMultipleAgents, so every agent has this part.
"""

import asyncio


class AgentToMultipleAgents:
    """The part of an agent that asks several agents at once."""

    async def ask_agents(self, names, question):
        """Ask the agents with these names the same question. Returns a dictionary: each name, and that agent's answer.

        An agent that is not in the directory, or that does not answer in time, has a
        line that says so in place of its answer, as ask_by_name() gives it.
        """
        answers = await asyncio.gather(*[self.ask_by_name(name, question) for name in names])
        return dict(zip(names, answers))
