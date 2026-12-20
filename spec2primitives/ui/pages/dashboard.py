"""The dashboard, the page at "/": the agents' cards and the chat."""

from nicegui import ui

from spec2primitives.ui.components.agent_card import agent_card
from spec2primitives.ui.components.agent_chat import agent_chat


def dashboard(agents):
    """Draw the dashboard's content. agents is the list ui_main.py fills."""
    shown = None  # the agents and states the cards were last drawn for

    @ui.refreshable
    def agent_cards():
        if not agents:
            ui.label("The agents are starting.")
        with ui.row():
            for agent in agents:
                agent_card(agent)

    def update():
        """Every second: draw the cards again, but only when an agent started or stopped."""
        nonlocal shown
        states = [(agent.agent_name, agent.is_alive()) for agent in agents]
        if states != shown:
            shown = states
            agent_cards.refresh()

    ui.label("Agents").classes("text-h6")
    agent_cards()
    ui.timer(1.0, update)
    with ui.card().classes("w-full"):
        ui.label("Chat").classes("text-h6")
        agent_chat(agents)
