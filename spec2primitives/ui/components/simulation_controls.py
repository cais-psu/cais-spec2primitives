"""The simulation's buttons: start, stop and reset, with its state and its time."""

from nicegui import ui

from spec2primitives.ui.components.status_badge import status_badge
from spec2primitives.ui.layout import CARD_ICON, MUTED


def simulation_controls(simulation):
    """Draw the row of buttons. simulation is the Simulation ui_main.py made."""
    shown = None  # the state the row was last drawn for

    @ui.refreshable
    def state_and_buttons():
        status_badge("running" if simulation.running else "stopped")
        ui.space()
        ui.button("Start", icon="play_arrow", on_click=simulation.start).set_enabled(not simulation.running)
        ui.button("Stop", icon="stop", on_click=simulation.stop).set_enabled(simulation.running)
        ui.button("Reset", icon="restart_alt", on_click=simulation.reset).props("outline")

    with ui.card().classes("w-full"):
        with ui.row().classes("items-center gap-3 w-full"):
            ui.icon("view_in_ar", size="md").classes(CARD_ICON)
            ui.label("Simulation").classes("font-bold")
            time_label = ui.label().classes(f"{MUTED} text-sm")
            state_and_buttons()

    def update():
        """Five times a second: show the time, and draw the state and the buttons again when it started or stopped."""
        nonlocal shown
        time_label.text = f"time {simulation.time:.1f} s"
        if simulation.running != shown:
            shown = simulation.running
            state_and_buttons.refresh()

    update()
    ui.timer(0.2, update)
