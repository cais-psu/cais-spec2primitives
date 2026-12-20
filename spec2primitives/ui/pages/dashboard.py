"""The dashboard, the page at "/": the running agents and the chat."""

from nicegui import ui

from spec2primitives.ui.components.agent_chat import agent_chat


def dashboard(agents):
    """Draw the dashboard's content. agents is the list ui_main.py fills."""

    @ui.refreshable
    def agent_list():
        if not agents:
            ui.label("The agents are starting.")
        for agent in agents:
            state = "running" if agent.is_alive() else "stopped"
            ui.label(f"{agent.agent_name}  ({agent.jid}): {state}")

    with ui.card().classes("w-full"):
        ui.label("Agents").classes("text-h6")
        agent_list()
        ui.timer(1.0, agent_list.refresh)
    with ui.card().classes("w-full"):
        ui.label("Chat").classes("text-h6")
        agent_chat(agents)
