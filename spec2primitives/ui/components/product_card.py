"""One product's card: its state, its manuals with a link to each, and its CAD files with a 3D view of each."""

from urllib.parse import quote

from nicegui import ui

from spec2primitives.ui.components.agent_card import ICONS
from spec2primitives.ui.components.cad_preview import cad_preview
from spec2primitives.ui.components.status_badge import status_badge
from spec2primitives.ui.layout import CARD_ICON, MUTED


def size_text(path):
    """A file's size for reading, such as "540 kB" or "13.4 MB"."""
    size = path.stat().st_size
    return f"{size / 1e6:.1f} MB" if size >= 1e6 else f"{max(round(size / 1e3), 1)} kB"


def product_card(agent):
    """Draw the card of one product agent, from the files in its product folder."""
    manuals = agent.documents
    cad_files = agent.cad_files()
    state = "running" if agent.is_alive() else "stopped"
    address = f"/products/{quote(agent.agent_name)}"  # where ui/app.py lets the browser get this product's files

    with ui.card().classes("w-full"):
        with ui.row().classes("items-center no-wrap w-full"):
            ui.icon(ICONS.get(type(agent).__name__, "smart_toy")).classes(f"{CARD_ICON} text-3xl")
            with ui.column().classes("gap-0"):
                ui.label(agent.agent_name).classes("font-bold")
                ui.label(f"manuals: {len(manuals)}, CAD files: {len(cad_files)}").classes(f"{MUTED} text-xs")
            ui.space()
            status_badge(state)

        ui.label("Manuals").classes("font-bold")
        for path in manuals:
            with ui.row().classes("items-center no-wrap gap-2"):
                ui.icon("picture_as_pdf").classes(CARD_ICON)
                ui.link(path.name, f"{address}/manuals/{quote(path.name)}", new_tab=True)  # the PDF opens in a new tab
                ui.label(size_text(path)).classes(f"{MUTED} text-sm")
        if not manuals:
            ui.label("none")

        ui.label("CAD files").classes("font-bold")
        ui.label("Click a file to see the part in 3D.").classes(f"{MUTED} text-xs")
        show = cad_preview()
        with ui.grid(columns=3).classes("w-full gap-x-6 gap-y-1"):
            for name in cad_files:
                path = agent.product_folder / "cad" / name
                with ui.row().classes("items-center no-wrap gap-2"):
                    file = ui.label(name).classes("cursor-pointer hover:underline")
                    file.on("click", lambda name=name, path=path: show(name, path, f"{address}/cad/{quote(name)}"))
                    ui.label(size_text(path)).classes(f"{MUTED} text-sm")
        if not cad_files:
            ui.label("none yet")
