"""Manual control: move one robot's joints and its gripper by hand, with buttons or with keys."""

import math

from nicegui import ui

from spec2primitives.ui.layout import CARD_ICON, MUTED

STEPS = {0.2: "0.2°", 2: "2°", 10: "10°"}  # how far one press turns a joint; the old page had 0.2° and 2°
FORWARD_KEYS = "qwerty"   # one key for each joint of the arm, from its base: one step forward
BACKWARD_KEYS = "asdfgh"  # the key below it: one step back
OPEN_KEY, CLOSE_KEY = "o", "c"


def manual_control(simulation):
    """Draw the card. simulation is the Simulation ui_main.py made."""
    motors = simulation.motors()
    robots = sorted({motor["robot"] for motor in motors})
    chosen = {"robot": robots[0], "step": 2}
    angles = []  # for each joint drawn: its motor and the label that shows its angle

    def arm():
        """The motors of the chosen robot's arm joints, from its base."""
        return [motor for motor in motors if motor["robot"] == chosen["robot"] and not motor["gripper"]]

    def gripper():
        """The motor of the chosen robot's gripper, or None."""
        return next((motor for motor in motors if motor["robot"] == chosen["robot"] and motor["gripper"]), None)

    def started():
        """True if the simulation is started. A motor moves its joint only then."""
        if not simulation.running:
            ui.notify("Start the simulation first.")
        return simulation.running

    def turn(motor, direction):
        """Move a motor's target one step forward (direction 1) or back (-1)."""
        if started():
            simulation.set_target(motor["name"], simulation.target(motor["name"]) + direction * math.radians(chosen["step"]))

    def grip(motor, close):
        """Close the gripper, to the far end of its joint's range, or open it, to the angle it starts at."""
        if motor and started():
            simulation.set_target(motor["name"], motor["range"][1] if close else motor["start"])

    @ui.refreshable
    def joints():
        """One row for each joint of the chosen robot's arm, and one for its gripper."""
        angles.clear()
        with ui.grid(columns="auto auto auto auto").classes("items-center gap-x-3 gap-y-1"):
            for motor, forward, backward in zip(arm(), FORWARD_KEYS, BACKWARD_KEYS):
                ui.label(motor["name"].removeprefix(chosen["robot"] + "_")).classes("text-sm")
                angles.append((motor, ui.label().classes(f"{MUTED} text-sm text-right w-16")))
                with ui.button_group().props("flat"):
                    ui.button(icon="remove", on_click=lambda motor=motor: turn(motor, -1)).props("dense outline")
                    ui.button(icon="add", on_click=lambda motor=motor: turn(motor, 1)).props("dense outline")
                ui.label(f"keys {backward} {forward}").classes(f"{MUTED} text-xs")
            if gripper():
                ui.label("gripper").classes("text-sm")
                angles.append((gripper(), ui.label().classes(f"{MUTED} text-sm text-right w-16")))
                with ui.button_group().props("flat"):
                    ui.button("Open", on_click=lambda: grip(gripper(), False)).props("dense outline")
                    ui.button("Close", on_click=lambda: grip(gripper(), True)).props("dense outline")
                ui.label(f"keys {OPEN_KEY} {CLOSE_KEY}").classes(f"{MUTED} text-xs")

    def choose_robot(event):
        chosen["robot"] = event.value
        joints.refresh()

    def key(event):
        """A key was pressed or held down: move the joint, or the gripper, that the key stands for."""
        letter = event.key.name.lower()
        if not event.action.keydown or len(letter) != 1:
            return
        if letter in FORWARD_KEYS[:len(arm())]:
            turn(arm()[FORWARD_KEYS.index(letter)], 1)
        elif letter in BACKWARD_KEYS[:len(arm())]:
            turn(arm()[BACKWARD_KEYS.index(letter)], -1)
        elif letter in (OPEN_KEY, CLOSE_KEY):
            grip(gripper(), letter == CLOSE_KEY)

    with ui.card():
        with ui.row().classes("items-center gap-3"):
            ui.icon("tune", size="md").classes(CARD_ICON)
            ui.label("Manual control").classes("font-bold")
        with ui.row().classes("items-center gap-3"):
            ui.toggle(robots, value=chosen["robot"], on_change=choose_robot).props("dense no-caps")
            ui.label("step").classes(f"{MUTED} text-sm")
            ui.toggle(STEPS).bind_value(chosen, "step").props("dense no-caps")
        joints()
        ui.label("A key works while no text box is being typed in.").classes(f"{MUTED} text-xs")
    ui.keyboard(on_key=key, ignore=["input", "select", "textarea"])  # also after a button was clicked

    def update():
        """Five times a second: show each joint's angle, in degrees, and whether the gripper is open or closed."""
        for motor, label in angles:
            angle = simulation.angle(motor["name"])
            if motor["gripper"] and abs(angle - motor["start"]) < 0.02:
                label.text = "open"
            elif motor["gripper"] and abs(angle - motor["range"][1]) < 0.02:
                label.text = "closed"
            else:
                label.text = f"{math.degrees(angle):.1f}°"

    update()
    ui.timer(0.2, update)
