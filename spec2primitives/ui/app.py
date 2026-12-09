"""The page in the browser, as in the old ui/app.py.

It lists the running agents and holds the chat panel (ui/components/agent_chat.py).
"""

from nicegui import ui

from spec2primitives.ui.components.agent_chat import agent_chat


def create_page(agents):
    """Register the page at http://localhost:8080. agents is the list ui_main.py fills."""

    @ui.refreshable
    def agent_list():
        if not agents:
            ui.label("The agents are starting.")
        for agent in agents:
            state = "running" if agent.is_alive() else "stopped"
            ui.label(f"{agent.agent_name}  ({agent.jid}): {state}")

    @ui.page("/")
    def index():
        ui.label("spec2primitives").classes("text-h5")
        ui.label("Agents").classes("text-h6")
        agent_list()
        ui.timer(1.0, agent_list.refresh)
        ui.label("Chat").classes("text-h6")
        agent_chat(agents)
