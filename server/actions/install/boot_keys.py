"""Text as keys that Proxmox can send, to type in the boot menu of an installer. Pure."""

# Seconds after the start in which the boot menu is there, and it still counts down.
MENU_SECONDS = 7
BETWEEN_KEYS = 0.05
BETWEEN_LINES = 1.5
KEYS = {" ": "spc", "/": "slash", ".": "dot", "-": "minus", "=": "equal", ";": "semicolon",
        ":": "shift-semicolon", '"': "shift-apostrophe", "\n": "ret", "\x1b": "esc"}


def keys_for(text: str) -> list[str]:
    unknown = sorted({letter for letter in text if letter not in KEYS and not (letter.isdigit() or "a" <= letter <= "z")})
    if unknown:
        raise ValueError(f"Cannot type: {''.join(unknown)}")
    return [KEYS.get(letter, letter) for letter in text]
