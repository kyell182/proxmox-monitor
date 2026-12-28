"""What is typed in the boot menu of the Ubuntu Server ISO, as keys that Proxmox can send. Pure."""

# Seconds after the start in which the boot menu is there, and it still counts down.
MENU_SECONDS = 7
BETWEEN_KEYS = 0.05
BETWEEN_LINES = 1.5
KEYS = {" ": "spc", "/": "slash", ".": "dot", "-": "minus", "=": "equal", ";": "semicolon",
        ":": "shift-semicolon", '"': "shift-apostrophe", "\n": "ret"}


def boot_lines(source: str) -> list[str]:
    """First `c` for the command line of GRUB, then start the installer with where its answers are."""
    return ["c", f'linux /casper/vmlinuz autoinstall "ds=nocloud;s={source}" ---\n', "initrd /casper/initrd\n", "boot\n"]


def keys_for(text: str) -> list[str]:
    unknown = sorted({letter for letter in text if letter not in KEYS and not (letter.isdigit() or "a" <= letter <= "z")})
    if unknown:
        raise ValueError(f"Cannot type: {''.join(unknown)}")
    return [KEYS.get(letter, letter) for letter in text]
