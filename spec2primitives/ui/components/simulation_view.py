"""A 3D view of the simulation: each shape of the scene, drawn where MuJoCo has it."""

import math

from nicegui import ui

from spec2primitives.ui.layout import MUTED


def draw(scene, number, shape, colour):
    """Draw one shape in its colour. number is its place in simulation.shapes(). Returns what update() moves."""
    if shape["kind"] == "mesh":
        return scene.stl(f"/simulation/shapes/{number}").material(colour)  # the shape's file
    if shape["kind"] == "box":
        return scene.box(*shape["size"]).material(colour)
    with scene.group() as standing:  # the page's cylinder lies along y and MuJoCo's stands along z: turned, inside a group
        scene.cylinder(shape["radius"], shape["radius"], shape["length"], 24).rotate(math.pi / 2, 0, 0).material(colour)
    return standing


def simulation_view(simulation):
    """Draw the view. simulation is the Simulation ui_main.py made."""
    drawn = None  # the simulated time the shapes were last moved for

    with ui.card().style("max-width: none"):
        with ui.scene(width=900, height=540, grid=(4, 8)) as scene:  # the grid is 4 m wide, with a line every 0.5 m
            shapes = [
                draw(scene, number, shape, colour)
                for number, (shape, colour) in enumerate(zip(simulation.shapes(), simulation.colours()))
            ]
        scene.move_camera(x=1.9, y=-1.6, z=2.2, look_at_x=0, look_at_y=0, look_at_z=1.1, duration=0)
        ui.label("Drag to turn the view, scroll to zoom.").classes(f"{MUTED} text-xs")

    def update():
        """Twenty times a second: move each shape to where it is now, if time has passed or was reset."""
        nonlocal drawn
        if simulation.time != drawn:
            drawn = simulation.time
            for shape, (position, rotation) in zip(shapes, simulation.poses()):
                shape.move(*position).rotate_R(rotation)

    update()
    ui.timer(0.05, update)
