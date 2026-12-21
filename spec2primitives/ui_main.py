"""Starts the browser page, the XMPP server, the agents and the simulation. __main__.py calls main() from here.

NiceGUI serves the page at http://localhost:8080. When NiceGUI starts, the XMPP
server and then the agents start in NiceGUI's event loop; when NiceGUI stops,
they stop too. The simulation is loaded here and not started; the control page starts it.
"""

import asyncio
import logging
import signal

import loguru
from nicegui import app, ui
from pyjabber.server import Server
from pyjabber.server_parameters import Parameters

from spec2primitives import agent_creator
from spec2primitives.simulation.simulation import Simulation
from spec2primitives.ui.app import create_pages
from spec2primitives.ui.layout import STATIC

agents = []
xmpp_server_task = None


async def start_agents():
    """Start the XMPP server, then every agent, as spade.run did up to code step 5a."""
    global xmpp_server_task
    loguru.logger.remove()
    server = Server(Parameters(host="localhost", database_in_memory=True))
    # The XMPP server takes over Ctrl+C when it starts. Give it back to NiceGUI,
    # so that Ctrl+C stops the agents through stop_agents().
    handlers = {number: signal.getsignal(number) for number in (signal.SIGINT, signal.SIGTERM, signal.SIGABRT)}
    xmpp_server_task = asyncio.create_task(server.start())
    await server.ready.wait()
    for number, handler in handlers.items():
        signal.signal(number, handler)

    resource_files = agent_creator.get_init_files("spec2primitives/initialization/resources/")
    product_files = agent_creator.get_init_files("spec2primitives/initialization/products/")

    cca = agent_creator.create_cca("spec2primitives/initialization/cca.json")
    user = agent_creator.create_user()
    resources = agent_creator.create_resource_agents(resource_files)
    products = agent_creator.create_product_agents(product_files)

    # The CCA starts first, so that it is there when the others register with it.
    for agent in [cca] + resources + [user] + products:
        await agent.start(auto_register=True)
        agents.append(agent)


async def stop_agents():
    """Stop every agent, then the XMPP server."""
    for agent in agents:
        await agent.stop()
    if xmpp_server_task is not None:
        xmpp_server_task.cancel()
        try:
            await xmpp_server_task
        except asyncio.CancelledError:
            pass


def main():
    logging.basicConfig(level=logging.INFO, format="%(name)s: %(message)s")
    simulation = Simulation()
    create_pages(agents, simulation)
    app.on_startup(start_agents)
    app.on_shutdown(stop_agents)
    app.on_shutdown(simulation.stop)
    ui.run(title="spec2primitives", host="127.0.0.1", reload=False, favicon=STATIC / "favicon.ico")
