"""The chat panel: pick an agent, type, and read the conversation, as in the old agent_chat.py.

What the operator types goes out through the User agent (User.say), and the
panel shows the User's chat_log, so the page never messages an agent itself.
The "New conversation" button empties that log and what each agent remembers.

The first choice in the agent picker is "auto", which is the central controller
agent (CCA): it decides who answers. With "auto" the panel shows the whole
conversation; with one agent picked, only what was said to and by that agent.

An agent's answer is drawn with its formatting (Markdown), and while a reply is
awaited the panel shows a waiting sign with the agent's name. When the CCA asks
which agent is meant, the answers it offers are drawn as buttons.
"""

from nicegui import ui

from spec2primitives.agents.shared_information.llm_agent import CCA_JID
from spec2primitives.agents.shared_information.user import User
from spec2primitives.ui.layout import MUTED


def agent_chat(agents):
    """Add the chat panel to the page. agents is the list ui_main.py fills."""
    shown = 0  # how many chat_log entries the panel has drawn

    def find_user():
        return next((agent for agent in agents if isinstance(agent, User)), None)

    @ui.refreshable
    def conversation():
        user = find_user()
        if user is None or agent_picker.value is None:
            return
        names = {str(agent.jid): agent.agent_name for agent in agents}
        for sender, receiver, text in user.chat_log:
            if agent_picker.value == CCA_JID or agent_picker.value in (sender, receiver):
                mine = sender == str(user.jid)
                with ui.chat_message(name=names.get(sender, sender), sent=mine):
                    if mine:
                        ui.label(text).classes("my-2")  # the operator's words, as typed; spaced as an answer is
                    else:
                        ui.markdown(text)  # an agent's answer, with its formatting
        if agent_picker.value == CCA_JID and user.choices:
            # The answers to the CCA's clarification question: a click sends that answer, as if typed.
            with ui.row().classes("gap-2"):
                for choice in user.choices:
                    ui.button(choice, on_click=lambda choice=choice: user.say(CCA_JID, choice)).props("outline no-caps")

    async def send():
        user = find_user()
        if user is None or agent_picker.value is None:
            ui.notify("Pick an agent first.")
            return
        if not text_box.value:
            return
        await user.say(agent_picker.value, text_box.value)
        text_box.value = ""

    def new_conversation():
        """Empty the chat: the User's log, and what each agent remembers of the conversation."""
        for agent in agents:
            agent.forget()

    def update():
        """Every half second: list the agents that have started, draw new messages, and show who is awaited."""
        nonlocal shown
        options = {
            str(agent.jid): "auto" if str(agent.jid) == CCA_JID else agent.agent_name
            for agent in agents
            if not isinstance(agent, User)
        }
        if options != agent_picker.options:
            agent_picker.set_options(options)
        if agent_picker.value is None and CCA_JID in options:
            agent_picker.set_value(CCA_JID)  # "auto" is the choice the page starts with
        user = find_user()
        if user is not None and len(user.chat_log) != shown:
            shown = len(user.chat_log)
            conversation.refresh()
        # The waiting sign: the agents a reply is awaited from, of those the panel shows.
        waits = user.waiting_for() if user is not None else {}
        waits = {jid: seconds for jid, seconds in waits.items() if agent_picker.value in (CCA_JID, jid)}
        names = {str(agent.jid): agent.agent_name for agent in agents}
        waiting_label.text = "Waiting for " + ", ".join(f"{names.get(jid, jid)} ({int(seconds)} s)" for jid, seconds in waits.items())
        waiting_row.set_visibility(bool(waits))

    with ui.row().classes("items-center"):
        agent_picker = ui.select({}, label="Agent", on_change=conversation.refresh).classes("w-64")
        text_box = ui.input("Message").classes("w-96").on("keydown.enter", send)
        ui.button("Send", on_click=send)
        ui.button("New conversation", on_click=new_conversation).props("outline")
    with ui.column().classes("w-full max-w-3xl"):
        conversation()
        with ui.row().classes("items-center gap-2") as waiting_row:
            ui.spinner("dots", size="lg")
            waiting_label = ui.label().classes(f"{MUTED} text-sm")
    waiting_row.set_visibility(False)
    ui.timer(0.5, update)
