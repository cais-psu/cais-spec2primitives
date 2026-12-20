"""Registers the pages of the site.

Each page is the shared frame (ui/layout.py) around its own content (ui/pages/).
"""

from nicegui import ui

from spec2primitives.ui.layout import frame
from spec2primitives.ui.pages.dashboard import dashboard
from spec2primitives.ui.pages.resources import resources


def create_pages(agents):
    """Register every page at http://localhost:8080. agents is the list ui_main.py fills."""

    @ui.page("/")
    def dashboard_page():
        frame(agents)
        dashboard(agents)

    @ui.page("/resources")
    def resources_page():
        frame(agents)
        resources(agents)
