"""A window with a 3D view of one CAD file."""

from nicegui import ui

from spec2primitives.tools.cad import stl_bounds
from spec2primitives.ui.layout import MUTED, PART


def cad_preview():
    """Draw the window, closed. Returns show(name, path, address), which opens it on one file."""
    with ui.dialog() as dialog, ui.card().style("max-width: none"):
        title = ui.label().classes("font-bold")
        size = ui.label().classes(f"{MUTED} text-sm")
        scene = ui.scene(width=720, height=480, grid=False)
        with ui.row().classes("items-center w-full"):
            ui.label("Drag to turn the part, scroll to zoom.").classes(f"{MUTED} text-xs")
            ui.space()
            ui.button("Close", on_click=dialog.close).props("flat")

    def show(name, path, address):
        """name is the file's name, path is where it is on disk, address is where the browser gets it."""
        low, high = stl_bounds(path)
        sides = [top - bottom for bottom, top in zip(low, high)]
        centre = [(bottom + top) / 2 for bottom, top in zip(low, high)]
        longest = max(sides)
        title.text = name
        size.text = "size: " + " x ".join(f"{side:.1f}" for side in sides) + " (in the file's own unit)"
        scene.clear()
        with scene:
            # The part is scaled so that its longest side is 1, and moved so that its centre is in the middle of the view.
            scene.stl(address).scale(1 / longest).move(*[-value / longest for value in centre]).material(PART)
        scene.move_camera(x=0.75, y=-0.75, z=0.6, look_at_x=0, look_at_y=0, look_at_z=0, duration=0)
        dialog.open()

    return show
