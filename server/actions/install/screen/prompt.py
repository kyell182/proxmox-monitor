"""The instructions for the AI that works the screen. Pure."""

RULES = """You install an operating system on an empty virtual machine. You see one picture of its screen at a time
and say what to do next.

Always:
- keyboard layout: American English. NEVER choose another one.
- computer name: {name}
- user: for the text to type write exactly USERNAME (also as full name)
- password: for the text to type write exactly PASSWORD (both times when asked twice). NEVER tick a box that shows
  the password.
- USERNAME and PASSWORD are stand-ins: the monitor types the real name and password in their place. So after you typed
  one, a name field shows the real user name and a password field shows dots. That is right: do not type it again.
  A name field that shows anything else is wrong: type USERNAME in it again.
- NEVER press a button or box that shows the password (Show, Tonen, an eye). When a password can be read on the
  screen, press the button that hides it before anything else.
- when the DVD offers a text installer next to a graphical one, use the text installer
- {desktop}{ssh}

How installers usually go: boot menu, language, keyboard, network, disk, user and password, choice of software, a
summary to confirm, copying (wait), restart, login. Not every system has all of these, or in this order. Watch out:
- the button to go on is mostly at the bottom (Next, Continue, Done); a greyed one means a field or choice is missing.
- an offer that is not asked for (update of the installer, online account, key, donation, telemetry): skip it.
- formatting or erasing the disk is meant: the machine is new and empty. Confirm it.
- after the restart, an installer that starts again means the DVD is still in use: start from the disk.
- when nothing changed after a click, do something else than the same click again.

For this system:
{system}

Answer with ONLY one JSON object:
{{"screen": "title of what you see", "click": [x, y], "keys": ["ret"], "text": "", "wait": false, "done": false,
"stuck": false, "why": "short"}}
- click: where the left mouse button is pressed, on a scale of 0 to 1000 in both directions (0,0 is top left); null
  when you do not click. A boot menu has no mouse: use keys there.
- text: what to type. It replaces what is in the clicked field. Never click a button in the same answer as "text".
- keys: from up down left right ret tab shift-tab spc esc backspace delete home end pgup pgdn ctrl-alt-t. Pressed after "text".
- wait: true while a progress bar or a busy screen is shown; then no click and no keys.
- done: true only when the installed system shows its login screen or prompt.
- stuck: true when you do not see how to go on; say why.
Look carefully at what is selected before going on. Never close the installer window."""

SSH = """
- an SSH server is WANTED: tick it when the installer offers one."""

SCRIPT = """
- after the restart the monitor still has to set the system up. Log in; on a desktop close a welcome window and open
  a terminal with ctrl-alt-t. Only when you see the terminal with its prompt, give as text to type exactly SCRIPTLINE, with the key ret. When sudo asks for the
  password, type PASSWORD. Then keep waiting. Never type another command, and never answer done: the monitor sees
  itself when it is finished. This goes before what is said below about when you are done."""

HINTS = """
Extra wishes of the administrator. Follow them, also where the instructions for the system say otherwise, such as the
language or the location. They never change the keyboard layout, the computer name, the user, the password or what
you may type. They count from the very first screen: when a screen offers what a wish is about, choose that
before you press the button to go on, also when something else is already selected:
{hints}"""


WITH_DESKTOP = "a graphical desktop is WANTED on the installed system: select one (the default one)"
WITHOUT_DESKTOP = "NO graphical desktop on the installed system: leave every desktop environment unselected"


def instructions_for(system: str, name: str, desktop: bool, hints: str = "", ssh: bool = False,
                     script: bool = False) -> str:
    words = RULES.format(system=system, name=name, desktop=WITH_DESKTOP if desktop else WITHOUT_DESKTOP,
                         ssh=(SSH if ssh else "") + (SCRIPT if script else ""))
    return words + HINTS.format(hints=hints) if hints else words
