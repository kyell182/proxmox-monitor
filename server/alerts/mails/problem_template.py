"""The e-mail about problems and their end: a summary, then per location a card for each."""

from alerts.mails.html_layout import button, card, chip, location, page
from alerts.mails.wording import counted, lasted, lasting
from alerts.planning.news import News
from alerts.planning.tracked import Tracked

PREFIX = "Proxmox Monitor"


def subject(news: News) -> str:
    if len(news.new) + len(news.solved) == 1:
        entry = (news.new or news.solved)[0]
        return f"{PREFIX}: {'opgelost: ' if news.solved else ''}{entry.title} ({entry.site_name})"
    parts = [counted(len(news.new), "probleem", "problemen") if news.new else "", f"{len(news.solved)} opgelost" if news.solved else ""]
    return f"{PREFIX}: {', '.join(part for part in parts if part)}"


def _heading(news: News) -> str:
    if not news.new:
        return "Goed nieuws: opgelost"
    return "1 probleem vraagt aandacht" if len(news.new) == 1 else f"{len(news.new)} problemen vragen aandacht"


def _plain_new(entry: Tracked, news: News) -> str:
    kind = "ERNSTIG" if entry.severity == "error" else "Waarschuwing"
    return f"- {kind}: {entry.title} ({lasting(entry, news.now)})\n  Wat je kunt doen: {entry.advice}"


def plain(news: News) -> str:
    blocks = [_heading(news)]
    for name, new, solved in news.by_location():
        lines = [name.upper()]
        lines += [_plain_new(entry, news) for entry in new]
        lines += [f"- Opgelost: {entry.title} ({lasted(entry, news.now)})" for entry in solved]
        blocks.append("\n".join(lines))
    if news.link:
        blocks.append(f"Open de monitor: {news.link}")
    return "\n\n".join(blocks) + "\n"


def _chips(news: News) -> list[str]:
    counts = [
        ("error", len(news.errors), "ernstig", "ernstig"),
        ("warning", len(news.warnings), "waarschuwing", "waarschuwingen"),
        ("solved", len(news.solved), "opgelost", "opgelost"),
    ]
    return [chip(tone, counted(amount, one, more)) for tone, amount, one, more in counts if amount]


def _rows(news: News) -> list[str]:
    rows: list[str] = []
    for name, new, solved in news.by_location():
        rows.append(location(name))
        rows += [card(entry.severity, entry.title, lasting(entry, news.now), entry.advice) for entry in new]
        rows += [card("solved", entry.title, lasted(entry, news.now)) for entry in solved]
    return [*rows, button(news.link)]


def coloured(news: News) -> str:
    tone = "solved" if not news.new else "error" if news.errors else "warning"
    preview = ", ".join(entry.title for entry in [*news.errors, *news.warnings, *news.solved])
    return page(tone, _heading(news), preview, _chips(news), _rows(news))
