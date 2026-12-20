"""One agent's card: its icon, name, address and state."""

from nicegui import ui

from spec2primitives.ui.components.status_badge import status_badge
from spec2primitives.ui.layout import CARD_ICON, MUTED

# The icon of each kind of agent, by the name of its class. Another kind gets a plain one.
ICONS = {
    "RobotAgent": "precision_manufacturing",
    "ProductAgent": "inventory_2",
    "User": "person",
    "CentralControllerAgent": "hub",
}


def agent_card(agent):
    """Draw the card of one agent."""
    state = "running" if agent.is_alive() else "stopped"
    with ui.card().classes("min-w-72"):
        with ui.row().classes("items-center no-wrap w-full"):
            ui.icon(ICONS.get(type(agent).__name__, "smart_toy")).classes(f"{CARD_ICON} text-3xl")
            with ui.column().classes("gap-0"):
                ui.label(agent.agent_name).classes("font-bold")
                ui.label(str(agent.jid)).classes(f"{MUTED} text-xs")
            ui.space()
            status_badge(state)
