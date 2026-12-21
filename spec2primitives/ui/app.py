"""Registers the addresses of the site: its pages, and the files a browser can open.

Each page is the shared frame (ui/layout.py) around its own content (ui/pages/).
"""

from fastapi import HTTPException
from fastapi.responses import FileResponse
from nicegui import app, ui

from spec2primitives.agents.intelligent_product.product_agent import ProductAgent
from spec2primitives.ui.layout import STATIC, frame
from spec2primitives.ui.pages.control import control
from spec2primitives.ui.pages.dashboard import dashboard
from spec2primitives.ui.pages.products import products
from spec2primitives.ui.pages.resources import resources


def create_pages(agents, simulation):
    """Register every page at http://localhost:8080. agents is the list ui_main.py fills, simulation the Simulation it made."""
    app.add_static_files("/static", STATIC)  # the site's own files, such as the logo

    @ui.page("/")
    def dashboard_page():
        frame(agents)
        dashboard(agents)

    @ui.page("/resources")
    def resources_page():
        frame(agents)
        resources(agents)

    @ui.page("/products")
    def products_page():
        frame(agents)
        products(agents)

    @ui.page("/control")
    def control_page():
        frame(agents)
        control(simulation)

    @app.get("/simulation/shapes/{number}")
    def shape_file(number: int):
        """Send the mesh file of one shape of the simulation to the browser, for the 3D view. number is its place in simulation.shapes()."""
        shapes = simulation.shapes()
        if 0 <= number < len(shapes) and shapes[number]["kind"] == "mesh":
            return FileResponse(shapes[number]["file"], headers={"Cache-Control": "no-cache"})  # the browser asks each time whether the file is still the same
        raise HTTPException(status_code=404)

    @app.get("/products/{product}/manuals/{manual}")
    def manual_file(product: str, manual: str):
        """Send one manual to the browser. Only a file that a product agent holds as a manual is sent."""
        for agent in agents:
            if isinstance(agent, ProductAgent) and agent.agent_name == product:
                for path in agent.documents:
                    if path.name == manual:
                        return FileResponse(path, media_type="application/pdf")
        raise HTTPException(status_code=404)

    @app.get("/products/{product}/cad/{cad_file}")
    def cad_file(product: str, cad_file: str):
        """Send one CAD file to the browser, for the 3D view. Only a file in a product's cad/ folder is sent."""
        for agent in agents:
            if isinstance(agent, ProductAgent) and agent.agent_name == product and cad_file in agent.cad_files():
                return FileResponse(agent.product_folder / "cad" / cad_file)
        raise HTTPException(status_code=404)
