"""Text as keys of a US keyboard, as Proxmox can send them. The installed system is told to use that layout. Pure."""

PLAIN = {" ": "spc", "-": "minus", "=": "equal", ";": "semicolon", "'": "apostrophe", ",": "comma", ".": "dot",
         "/": "slash", "\\": "backslash", "[": "bracket_left", "]": "bracket_right", "`": "grave_accent", "\n": "ret"}
SHIFTED = {"_": "minus", "+": "equal", ":": "semicolon", '"': "apostrophe", "<": "comma", ">": "dot", "?": "slash",
           "|": "backslash", "{": "bracket_left", "}": "bracket_right", "~": "grave_accent",
           **{symbol: str(number) for number, symbol in enumerate("!@#$%^&*(", 1)}, ")": "0"}


def _key(letter: str) -> str | None:
    if letter.isascii() and (letter.isdigit() or letter.islower()):
        return letter
    if letter.isascii() and letter.isupper():
        return f"shift-{letter.lower()}"
    if letter in PLAIN:
        return PLAIN[letter]
    return f"shift-{SHIFTED[letter]}" if letter in SHIFTED else None


def keys_for(text: str) -> list[str]:
    keys = [_key(letter) for letter in text]
    if None in keys:
        raise ValueError("Dit kan de monitor niet typen: gebruik alleen letters zonder accent, cijfers en gewone leestekens.")
    return keys
