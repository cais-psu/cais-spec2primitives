"""The products page, at "/products": each product's manuals and CAD files."""

from nicegui import ui

from spec2primitives.agents.intelligent_product.product_agent import ProductAgent
from spec2primitives.ui.components.product_card import product_card


def products(agents):
    """Draw the page's content. agents is the list ui_main.py fills."""
    shown = None  # the products and states the cards were last drawn for

    def product_agents():
        return [agent for agent in agents if isinstance(agent, ProductAgent)]

    @ui.refreshable
    def product_cards():
        if not product_agents():
            ui.label("No product has started yet.")
        for agent in product_agents():
            product_card(agent)

    def update():
        """Every second: draw the cards again, but only when a product started or stopped."""
        nonlocal shown
        states = [(agent.agent_name, agent.is_alive()) for agent in product_agents()]
        if states != shown:
            shown = states
            product_cards.refresh()

    ui.label("Products").classes("text-h6")
    product_cards()
    ui.timer(1.0, update)
