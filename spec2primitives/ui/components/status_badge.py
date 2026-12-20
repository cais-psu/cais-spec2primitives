"""A coloured badge for a state, such as "running" or "stopped"."""

from nicegui import ui

from spec2primitives.ui.layout import STATE_COLOURS


def status_badge(state):
    """Draw the badge. A state with no colour in layout.py is grey."""
    return ui.badge(state, color=STATE_COLOURS.get(state, "grey"))
