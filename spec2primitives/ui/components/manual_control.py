"""Manual control: move one robot's joints, its gripper and its controlled point by hand, with buttons or with keys."""

import math

from nicegui import ui

from spec2primitives.ui.components.manual_control_jog import SPEEDS, STEPS, Jog
from spec2primitives.ui.components.manual_control_keys import (
    AXIS_KEYS, BACKWARD_KEYS, CLOSE_KEY, FORWARD_KEYS, OPEN_KEY, manual_control_keys,
)
from spec2primitives.ui.layout import CARD_ICON, MUTED


def manual_control(simulation):
    """Draw the card. simulation is the Simulation ui_main.py made."""
    motors = simulation.motors()
    robots = sorted({motor["robot"] for motor in motors})
    # The card begins in continuous mode. "joint" and "point": the speed, or in step mode the step.
    chosen = {"robot": robots[0], "continuous": True, "joint": 10, "point": 50}
    jog = Jog(simulation, chosen)  # does what a press and a release ask for
    angles = []     # for each joint drawn: its motor and the label that shows its angle
    positions = []  # for x, y and z: the label that shows where the controlled point is
    amounts = {}    # the choice of the step, or of the speed, for the joints and for the controlled point

    def arm():
        """The motors of the chosen robot's arm joints, from its base."""
        return [motor for motor in motors if motor["robot"] == chosen["robot"] and not motor["gripper"]]

    def gripper():
        """The motor of the chosen robot's gripper, or None."""
        return next((motor for motor in motors if motor["robot"] == chosen["robot"] and motor["gripper"]), None)

    def buttons(what):
        """A − and a + button for a joint or an axis. In continuous mode it moves for as long as one is held."""
        with ui.button_group().props("flat"):
            for icon, direction in (("remove", -1), ("add", 1)):
                button = ui.button(icon=icon).props("dense outline")
                button.on("mousedown", lambda direction=direction: jog.press(what, direction))
                button.on("mouseup", lambda: jog.release(what))
                button.on("mouseleave", lambda: jog.release(what))  # the mouse left the button while it was held

    @ui.refreshable
    def joints():
        """One row for each joint of the chosen robot's arm, and one for its gripper."""
        angles.clear()
        with ui.grid(columns="auto auto auto auto").classes("items-center gap-x-3 gap-y-1"):
            for motor, forward, backward in zip(arm(), FORWARD_KEYS, BACKWARD_KEYS):
                ui.label(motor["name"].removeprefix(chosen["robot"] + "_")).classes("text-sm")
                angles.append((motor, ui.label().classes(f"{MUTED} text-sm text-right w-16")))
                buttons(motor["name"])
                ui.label(f"keys {backward} {forward}").classes(f"{MUTED} text-xs")
            if gripper():
                ui.label("gripper").classes("text-sm")
                angles.append((gripper(), ui.label().classes(f"{MUTED} text-sm text-right w-16")))
                with ui.button_group().props("flat"):
                    ui.button("Open", on_click=lambda: jog.grip(gripper(), False)).props("dense outline")
                    ui.button("Close", on_click=lambda: jog.grip(gripper(), True)).props("dense outline")
                ui.label(f"keys {OPEN_KEY} {CLOSE_KEY}").classes(f"{MUTED} text-xs")

    def choose_robot(event):
        chosen["robot"] = event.value
        jog.release_all()
        joints.refresh()

    def choose_mode(event):
        """Step or Continuous was picked: the two choices below become steps, or speeds, with the middle one picked."""
        chosen["continuous"] = event.value == "Continuous"
        jog.release_all()
        for kind, choice in amounts.items():
            options = (SPEEDS if chosen["continuous"] else STEPS)[kind]
            choice.set_options(options, value=list(options)[1])

    with ui.card():
        with ui.row().classes("items-center gap-3"):
            ui.icon("tune", size="md").classes(CARD_ICON)
            ui.label("Manual control").classes("font-bold")
        with ui.row().classes("items-center gap-3"):
            ui.toggle(robots, value=chosen["robot"], on_change=choose_robot).props("dense no-caps")
            ui.toggle(["Step", "Continuous"], value="Continuous", on_change=choose_mode).props("dense no-caps")
        with ui.row().classes("items-center gap-3"):
            ui.label("Joints").classes("text-sm font-bold")
            amounts["joint"] = ui.toggle(SPEEDS["joint"]).bind_value(chosen, "joint").props("dense no-caps")
        joints()
        with ui.row().classes("items-center gap-3"):
            ui.label("Cartesian").classes("text-sm font-bold")
            amounts["point"] = ui.toggle(SPEEDS["point"]).bind_value(chosen, "point").props("dense no-caps")
        with ui.grid(columns="auto auto auto auto").classes("items-center gap-x-3 gap-y-1"):
            for axis, (back, forward, shown) in AXIS_KEYS.items():
                ui.label(axis).classes("text-sm")
                positions.append(ui.label().classes(f"{MUTED} text-sm text-right w-20"))
                buttons(axis)
                ui.label(f"keys {shown}").classes(f"{MUTED} text-xs")
        ui.label("x, y and z are the scene's. The tool moves without turning.").classes(f"{MUTED} text-xs")
        ui.label("A key works while no text box is being typed in.").classes(f"{MUTED} text-xs")
    manual_control_keys(arm, gripper, jog)

    def update():
        """Five times a second: show each joint's angle in degrees, whether the gripper is open or closed, and where the controlled point is."""
        for motor, label in angles:
            angle = simulation.angle(motor["name"])
            if motor["gripper"] and abs(angle - motor["start"]) < 0.02:
                label.text = "open"
            elif motor["gripper"] and abs(angle - motor["range"][1]) < 0.02:
                label.text = "closed"
            else:
                label.text = f"{math.degrees(angle):.1f}°"
        for label, position in zip(positions, simulation.controlled_point(chosen["robot"])):
            label.text = f"{1000 * position:.1f} mm"

    update()
    ui.timer(0.2, update)
