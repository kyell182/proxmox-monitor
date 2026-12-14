"""The words of one notification. A phone shows only a few lines."""

from alerts.planning.news import News

SHOWN_LINES = 4


def _title(news: News) -> str:
    if news.errors:
        return f"{len(news.errors)} fout" + ("en" if len(news.errors) > 1 else "")
    if news.warnings:
        return f"{len(news.warnings)} aandachtspunt" + ("en" if len(news.warnings) > 1 else "")
    return "Opgelost"


def push_message(news: News) -> tuple[str, str]:
    """Title and text."""
    lines = [f"{entry.site_name}: {entry.title}" for entry in [*news.errors, *news.warnings]]
    lines += [f"{entry.site_name}: opgelost: {entry.title}" for entry in news.solved]
    shown = lines[:SHOWN_LINES]
    if len(lines) > SHOWN_LINES:
        shown.append(f"en nog {len(lines) - SHOWN_LINES}")
    return f"Proxmox Monitor: {_title(news)}", "\n".join(shown)
