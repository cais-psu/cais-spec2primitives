"""The resources page, at "/resources": each resource's facts and primitives."""

from nicegui import ui

from spec2primitives.agents.resource_agent.resource_agent import ResourceAgent
from spec2primitives.ui.components.resource_card import resource_card


def resources(agents):
    """Draw the page's content. agents is the list ui_main.py fills."""
    shown = None  # the resources and states the cards were last drawn for

    def resource_agents():
        return [agent for agent in agents if isinstance(agent, ResourceAgent)]

    @ui.refreshable
    def resource_cards():
        if not resource_agents():
            ui.label("No resource has started yet.")
        for agent in resource_agents():
            resource_card(agent)

    def update():
        """Every second: draw the cards again, but only when a resource started or stopped."""
        nonlocal shown
        states = [(agent.agent_name, agent.is_alive()) for agent in resource_agents()]
        if states != shown:
            shown = states
            resource_cards.refresh()

    ui.label("Resources").classes("text-h6")
    resource_cards()
    ui.timer(1.0, update)
