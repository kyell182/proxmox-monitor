"""The test e-mail: says the settings work and shows what a real alert will look like."""

from alerts.mails.html_layout import button, card, chip, location, page

TEXT = "Dit is een testmail van Proxmox Monitor. De instellingen werken."
EXAMPLE_TITLE = "Opslag local-lvm 92% vol"
EXAMPLE_ADVICE = "Ruim bestanden of back-ups op, of voeg opslag toe voordat hij vol is."


def plain(link: str) -> str:
    example = f"Zo ziet een melding eruit (voorbeeld, er is niets aan de hand):\n- {EXAMPLE_TITLE}\n  Wat je kunt doen: {EXAMPLE_ADVICE}"
    return "\n\n".join(part for part in (TEXT, example, f"Open de monitor: {link}" if link else "") if part) + "\n"


def coloured(link: str) -> str:
    rows = [
        card("solved", "De instellingen werken", advice=""),
        location("Voorbeeld: zo ziet een melding eruit"),
        card("warning", EXAMPLE_TITLE, "voorbeeld, er is niets aan de hand", EXAMPLE_ADVICE),
        button(link),
    ]
    return page("solved", "Testmail", TEXT, [chip("solved", "Mail werkt")], rows)
