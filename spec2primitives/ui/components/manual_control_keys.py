"""The keys of manual control: which key moves which joint, the gripper, or the controlled point."""

import json

from nicegui import ui

FORWARD_KEYS = "qwerty"   # one key for each joint of the arm, from its base: forward
BACKWARD_KEYS = "asdfgh"  # the key below it: back
OPEN_KEY, CLOSE_KEY = "o", "c"
AXIS_KEYS = {  # for each axis: the key that moves the controlled point back along it, the key that moves it forward,
    "x": ("ArrowLeft", "ArrowRight", "← →"),  # and how the card shows the two. The old page's keys.
    "y": ("ArrowDown", "ArrowUp", "↓ ↑"),
    "z": ("PageDown", "PageUp", "PgDn PgUp"),
}
# Two things the browser has to do itself. The keys of the axes also scroll a page: the first part keeps them
# from it, unless a text box is being typed in. And when the window is left, by a click elsewhere or by Alt+Tab,
# the browser never tells that a held key was let go: the second part tells that the window was left.
IN_THE_BROWSER = """<script>
document.addEventListener("keydown", event => {
    const typing = ["INPUT", "SELECT", "TEXTAREA"].includes(document.activeElement.tagName);
    if (!typing && %s.includes(event.key)) event.preventDefault();
});
window.addEventListener("blur", () => emitEvent("window_left"));
</script>""" % json.dumps([key for back, forward, shown in AXIS_KEYS.values() for key in (back, forward)])


def manual_control_keys(arm, gripper, jog):
    """Listen for the keys, for as long as the page is open.

    arm() and gripper() are the card's: they give the chosen robot's motors. jog is the card's Jog, which its buttons call too.
    """
    def moved_by(name):
        """Return what the key with this name moves and which way: a joint's motor or an axis, and 1 or -1. Or None."""
        for axis, (back, forward, shown) in AXIS_KEYS.items():
            if name in (back, forward):
                return axis, 1 if name == forward else -1
        letter = name.lower()
        if len(letter) == 1 and letter in FORWARD_KEYS[:len(arm())]:
            return arm()[FORWARD_KEYS.index(letter)]["name"], 1
        if len(letter) == 1 and letter in BACKWARD_KEYS[:len(arm())]:
            return arm()[BACKWARD_KEYS.index(letter)]["name"], -1
        return None

    def key(event):
        """A key was pressed, is held down, or was let go."""
        name = event.key.name  # "q", or "ArrowLeft"
        if event.action.keyup:
            if moved_by(name):
                jog.release(moved_by(name)[0])
        elif event.modifiers.ctrl or event.modifiers.alt or event.modifiers.meta:
            return  # Ctrl with r reloads the page: it is not the r that turns a joint
        elif name.lower() in (OPEN_KEY, CLOSE_KEY):
            jog.grip(gripper(), name.lower() == CLOSE_KEY)
        elif moved_by(name):
            jog.press(*moved_by(name))

    ui.keyboard(on_key=key, ignore=["input", "select", "textarea"])  # also after a button was clicked
    ui.add_head_html(IN_THE_BROWSER)
    ui.on("window_left", jog.release_all)
