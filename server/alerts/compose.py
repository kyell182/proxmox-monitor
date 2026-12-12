"""Writes the e-mails, in Dutch."""

from email.message import EmailMessage
from email.utils import formataddr

from alerts.html_layout import card, page
from alerts.tracked import Tracked

PREFIX = "Proxmox Monitor"
TEST_TEXT = "Dit is een testmail van Proxmox Monitor. De instellingen werken."


def _message(sender: str, recipients: list[str], subject: str, body: str, coloured: str) -> EmailMessage:
    message = EmailMessage()
    message["From"] = formataddr((PREFIX, sender))
    message["To"] = ", ".join(recipients)
    # A name from Proxmox must not be able to add a line to the headers.
    message["Subject"] = " ".join(subject.split())
    message.set_content(body)
    # Mail programs show this one; the plain text stays for those that cannot.
    message.add_alternative(coloured, subtype="html")
    return message


def _subject(new: list[Tracked], solved: list[Tracked]) -> str:
    if len(new) + len(solved) == 1:
        entry = (new or solved)[0]
        return f"{PREFIX}: {'opgelost: ' if solved else ''}{entry.title} ({entry.site_name})"
    counted = [f"{len(new)} problemen" if new else "", f"{len(solved)} opgelost" if solved else ""]
    return f"{PREFIX}: {', '.join(part for part in counted if part)}"


def _body(new: list[Tracked], solved: list[Tracked]) -> str:
    parts = []
    if new:
        parts.append("Aandacht nodig:\n\n" + "\n\n".join(f"- {entry.title} ({entry.site_name})\n  {entry.advice}" for entry in new))
    if solved:
        parts.append("Opgelost:\n\n" + "\n".join(f"- {entry.title} ({entry.site_name})" for entry in solved))
    return "\n\n".join(parts) + "\n"


def _heading(new: list[Tracked], solved: list[Tracked]) -> str:
    if not new:
        return "Goed nieuws: opgelost"
    return "1 probleem vraagt aandacht" if len(new) == 1 else f"{len(new)} problemen vragen aandacht"


def _coloured(new: list[Tracked], solved: list[Tracked]) -> str:
    tone = "solved" if not new else "error" if any(entry.severity == "error" for entry in new) else "warning"
    cards = [card(entry.severity, entry.title, entry.site_name, entry.advice) for entry in new]
    cards += [card("solved", entry.title, entry.site_name) for entry in solved]
    return page(tone, _heading(new, solved), cards)


def alert_mail(sender: str, recipients: list[str], new: list[Tracked], solved: list[Tracked]) -> EmailMessage:
    return _message(sender, recipients, _subject(new, solved), _body(new, solved), _coloured(new, solved))


def test_mail(sender: str, recipient: str) -> EmailMessage:
    coloured = page("solved", "Testmail", [card("solved", "De instellingen werken", advice=TEST_TEXT)])
    return _message(sender, [recipient], f"{PREFIX}: testmail", TEST_TEXT, coloured)
