"""The control page, at "/control": the simulation's buttons, its 3D view, and manual control of the robots."""

from nicegui import ui

from spec2primitives.ui.components.manual_control import manual_control
from spec2primitives.ui.components.simulation_controls import simulation_controls
from spec2primitives.ui.components.simulation_view import simulation_view


def control(simulation):
    """Draw the page's content. simulation is the Simulation ui_main.py made."""
    ui.label("Control").classes("text-h6")
    simulation_controls(simulation)
    with ui.row().classes("w-full items-start"):  # side by side, or one below the other in a narrow window
        simulation_view(simulation)
        manual_control(simulation)
