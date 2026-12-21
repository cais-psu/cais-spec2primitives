"""The frame every page shares: the header, the sidebar and the colours.

A page calls frame(agents) first and then draws its own content. The colours
are named here, so the look of the whole site is changed in this one file.
"""

from pathlib import Path

from nicegui import ui

from spec2primitives.settings import LLM_MODEL

TITLE = "Penn State CAIS Lab Multi-Agent Manufacturing System"

# The site's own files, in ui/static/. ui/app.py lets the browser get them at /static.
STATIC = Path(__file__).parent / "static"
LOGO = "/static/favicon.ico"  # the Penn State mark of the old site: the header's logo and the browser tab's icon

# The colours, as Tailwind classes. The header's and the sidebar's are those of the old ui/app.py.
PAGE = "bg-slate-100"
HEADER = "bg-slate-900 text-white"
HEADER_TITLE = "text-white"
MODEL_BADGE = "blue"  # the badge with the LLM's name, as the old site's mode badge
SIDEBAR = "bg-slate-800"
SIDEBAR_HEADING = "text-slate-400"
LINK = "text-slate-200 hover:bg-slate-700"
LINK_ICON = "text-slate-300"
CARD_ICON = "text-slate-600"
MUTED = "text-slate-500"

# The colour of each state, as Quasar colour names: for the header's dot and the status badges.
STATE_COLOURS = {"running": "green", "starting": "yellow", "stopped": "red"}
MISSING = "orange"  # the badge of a fact that no source gives
PART = "#94a3b8"  # a CAD part, or a link of a robot, in a 3D view

# The sidebar's links: label, address, icon. A new page adds one line here.
PAGES = [
    ("dashboard", "/", "dashboard"),
    ("resources", "/resources", "precision_manufacturing"),
    ("products", "/products", "inventory_2"),
    ("control", "/control", "gamepad"),
]


def system_state(agents):
    """Return the state shown in the header, read from the agents."""
    if not agents:
        return "starting"
    if all(agent.is_alive() for agent in agents):
        return "running"
    return "stopped"


def frame(agents):
    """Draw the header and the sidebar. agents is the list ui_main.py fills."""
    ui.query("body").classes(PAGE)
    with ui.header().classes(f"{HEADER} items-center gap-4 px-6"):
        with ui.link(target="/").classes("no-underline flex items-center gap-3"):  # a click leads to the dashboard
            ui.image(LOGO).classes("w-8 h-8")
            ui.label(TITLE).classes(f"{HEADER_TITLE} text-lg font-bold")
        ui.space()
        state_icon = ui.icon("circle").classes("text-sm")
        state_label = ui.label().classes("text-sm")
        ui.badge(LLM_MODEL).props(f"color={MODEL_BADGE} outline")  # the model every agent's LLM is

    def show_state():
        state = system_state(agents)
        state_icon.props(f"color={STATE_COLOURS[state]}")
        state_label.text = state.capitalize()

    show_state()
    ui.timer(1.0, show_state)

    with ui.left_drawer(value=True).classes(SIDEBAR).props("width=240 bordered"):
        ui.label("Navigation").classes(f"{SIDEBAR_HEADING} text-xs uppercase tracking-wider px-4 pt-4 pb-2")
        for label, address, icon in PAGES:
            with ui.link(target=address).classes("no-underline w-full"):
                with ui.row().classes(f"{LINK} items-center no-wrap gap-3 px-4 py-2 rounded w-full"):
                    ui.icon(icon).classes(LINK_ICON)
                    ui.label(label).classes("text-sm")
