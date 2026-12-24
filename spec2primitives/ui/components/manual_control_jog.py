"""Jogging: what a press of manual control does. It moves a joint or the controlled point by one step,
or, in continuous mode, at a speed for as long as the button or the key is held."""

import math
import time

from nicegui import ui

# Step mode: one press moves by a step. The old page had 0.2° and 2°, and 2 mm and 10 mm.
STEPS = {"joint": {0.2: "0.2°", 2: "2°", 10: "10°"}, "point": {2: "2 mm", 10: "10 mm", 50: "50 mm"}}
# Continuous mode: it moves at a speed for as long as the button or the key is held.
SPEEDS = {"joint": {2: "2°/s", 10: "10°/s", 30: "30°/s"}, "point": {10: "10 mm/s", 50: "50 mm/s", 100: "100 mm/s"}}
AXES = "xyz"  # what is moved is a joint, named by its motor, or the controlled point along one of these
TICK = 0.05   # in continuous mode: seconds between two small movements of what is held


class Jog:
    def __init__(self, simulation, chosen):
        """chosen is the card's: the robot, whether continuous mode is on, and the step or the speed for a joint and for the point."""
        self.simulation = simulation
        self.chosen = chosen
        self.held = {}  # in continuous mode: what is being moved now, and which way, 1 (forward) or -1 (back)
        self.moved_at = time.monotonic()  # when what is held was last moved
        self.client = ui.context.client   # the browser window the card is drawn in
        ui.timer(TICK, self.move_held)

    def started(self):
        """True if the simulation is started. A motor moves its joint only then."""
        if not self.simulation.running:
            ui.notify("Start the simulation first.")
        return self.simulation.running

    def press(self, what, direction):
        """A button or a key was pressed: in step mode move by one step, in continuous mode begin to move."""
        if not self.started():
            return
        if self.chosen["continuous"]:
            self.held[what] = direction
        else:
            self.move(what, direction * self.chosen["point" if what in AXES else "joint"])

    def release(self, what):
        """The button or the key was let go: in continuous mode, stop moving it."""
        self.held.pop(what, None)

    def release_all(self):
        """Stop moving everything: the window was left, or another robot or mode was picked."""
        self.held.clear()

    def grip(self, motor, close):
        """Close a gripper, to the far end of its joint's range, or open it, to the angle it starts at."""
        if motor and self.started():
            self.simulation.set_target(motor["name"], motor["range"][1] if close else motor["start"])

    def move(self, what, amount):
        """Turn a joint by amount, in degrees, or move the controlled point along an axis by amount, in mm.

        If the arm does not reach there, say so and stop moving it.
        """
        if what not in AXES:
            self.simulation.set_target(what, self.simulation.target(what) + math.radians(amount))
            return
        movement = [0, 0, 0]
        movement[AXES.index(what)] = amount / 1000  # millimetres to metres
        if not self.simulation.move_controlled_point(self.chosen["robot"], movement):
            self.release(what)
            ui.notify(f"{self.chosen['robot']} does not reach further that way.")

    def move_held(self):
        """Every TICK, in continuous mode: move what is held by its speed times the time that went by."""
        went_by, self.moved_at = min(time.monotonic() - self.moved_at, 4 * TICK), time.monotonic()
        if not self.simulation.running or not self.client.has_socket_connection:
            self.release_all()  # stopped, or the browser window is gone: nothing goes on moving
        for what, direction in list(self.held.items()):
            self.move(what, direction * self.chosen["point" if what in AXES else "joint"] * went_by)
