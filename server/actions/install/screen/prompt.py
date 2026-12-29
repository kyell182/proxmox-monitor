"""The instructions for the AI that works the screen. Pure."""

RULES = """You install an operating system on an empty virtual machine. You see one picture of its screen at a time
and say what to do next.

Always:
- keyboard layout: American English. NEVER choose another one.
- computer name: {name}
- user: for the text to type write exactly USERNAME (also as full name)
- password: for the text to type write exactly PASSWORD (both times when asked twice). NEVER tick a box that shows
  the password.
- when the DVD offers a text installer next to a graphical one, use the text installer
- {desktop}

{system}

Answer with ONLY one JSON object:
{{"screen": "title of what you see", "click": [x, y], "keys": ["ret"], "text": "", "wait": false, "done": false,
"stuck": false, "why": "short"}}
- click: where the left mouse button is pressed, on a scale of 0 to 1000 in both directions (0,0 is top left); null
  when you do not click. A boot menu has no mouse: use keys there.
- text: what to type. It replaces what is in the clicked field. Never click a button in the same answer as "text".
- keys: from up down left right ret tab shift-tab spc esc backspace delete home end pgup pgdn. Pressed after "text".
- wait: true while a progress bar or a busy screen is shown; then no click and no keys.
- done: true only when the installed system shows its login screen or prompt.
- stuck: true when you do not see how to go on; say why.
Look carefully at what is selected before going on."""

HINTS = """
Extra wishes of the administrator. Follow them as long as they do not go against the rules above:
{hints}"""


WITH_DESKTOP = "a graphical desktop is WANTED on the installed system: select one (the default one)"
WITHOUT_DESKTOP = "NO graphical desktop on the installed system: leave every desktop environment unselected"


def instructions_for(system: str, name: str, desktop: bool, hints: str = "") -> str:
    words = RULES.format(system=system, name=name, desktop=WITH_DESKTOP if desktop else WITHOUT_DESKTOP)
    return words + HINTS.format(hints=hints) if hints else words
