"""One resource's card: its state, its facts with their sources, and its primitives."""

from nicegui import ui

from spec2primitives.ui.components.agent_card import ICONS
from spec2primitives.ui.components.status_badge import status_badge
from spec2primitives.ui.layout import CARD_ICON, MISSING, MUTED


def as_text(value):
    """A fact's value on one line: the items of a list are joined with commas."""
    return ", ".join(str(item) for item in value) if isinstance(value, list) else str(value)


def resource_card(agent):
    """Draw the card of one resource agent, from the description it holds (its primitives.json)."""
    facts = agent.description["facts"]
    primitives = agent.description["primitives"]
    missing = [name for name, fact in facts.items() if fact["value"] == "missing"]
    state = "running" if agent.is_alive() else "stopped"

    with ui.card().classes("w-full"):
        with ui.row().classes("items-center no-wrap w-full"):
            ui.icon(ICONS.get(type(agent).__name__, "smart_toy")).classes(f"{CARD_ICON} text-3xl")
            with ui.column().classes("gap-0"):
                ui.label(agent.agent_name).classes("font-bold")
                ui.label(f"{len(facts)} facts, {len(missing)} missing, {len(primitives)} primitives").classes(f"{MUTED} text-xs")
            ui.space()
            status_badge(state)

        ui.label("Facts").classes("font-bold")
        with ui.grid(columns="14rem 1fr 2fr").classes("w-full gap-x-6 gap-y-1"):
            for heading in ("Fact", "Value", "Source"):
                ui.label(heading).classes(f"{MUTED} text-xs uppercase")
            for name, fact in facts.items():
                ui.label(name)
                if name in missing:
                    ui.badge("missing", color=MISSING).classes("justify-self-start self-center")
                else:
                    ui.label(as_text(fact["value"]))
                ui.label(fact.get("source", "")).classes(f"{MUTED} text-sm")

        ui.label("Primitives").classes("font-bold")
        for primitive in primitives:
            with ui.expansion(primitive["name"], caption=primitive["does"]).classes("w-full"):
                ui.label("Parameters").classes(f"{MUTED} text-xs uppercase")
                for parameter in primitive["parameters"]:
                    ui.label(f"{parameter['name']} ({parameter['type']}, {parameter['unit']}): {parameter['meaning']}")
                if not primitive["parameters"]:
                    ui.label("none")
                for heading in ("needs", "changes", "limits"):
                    ui.label(heading).classes(f"{MUTED} text-xs uppercase")
                    for line in primitive[heading] or ["none"]:
                        ui.label(line)
