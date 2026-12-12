"""The coloured version of an e-mail. Mail programs only understand tables and styles on the element itself."""

from html import escape

# Accent, background and label of a card, per kind of news.
TONES = {
    "error": ("#d93a4a", "#fdecee", "Ernstig"),
    "warning": ("#d98a00", "#fff5e0", "Waarschuwing"),
    "solved": ("#1a9d5a", "#e8f7ef", "Opgelost"),
}
FONT = "font-family:Segoe UI,Arial,sans-serif;"

CARD = """<tr><td style="padding:0 24px 12px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:{background};border-left:5px solid {accent};border-radius:8px;">
<tr><td style="padding:14px 16px;{font}">
<div style="font-size:11px;font-weight:700;letter-spacing:1px;text-transform:uppercase;color:{accent};">{label}{site}</div>
<div style="font-size:16px;font-weight:700;color:#14213d;padding-top:4px;">{title}</div>
{advice}</td></tr></table></td></tr>"""

PAGE = """<!doctype html>
<html lang="nl"><body style="margin:0;padding:0;background:#eef1f6;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#eef1f6;"><tr><td align="center" style="padding:24px 12px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:560px;background:#ffffff;border-radius:12px;overflow:hidden;">
<tr><td style="background:#0b1426;padding:20px 24px;border-bottom:4px solid {accent};{font}">
<div style="font-size:13px;font-weight:700;letter-spacing:2px;color:#22d3ee;">PROXMOX MONITOR</div>
<div style="font-size:22px;font-weight:700;color:#ffffff;padding-top:6px;">{heading}</div></td></tr>
<tr><td style="height:20px;"></td></tr>
{cards}
<tr><td style="padding:8px 24px 20px;font-size:12px;color:#6b7690;{font}">Deze mail komt van je meldregels. Pas ze aan onder Instellingen.</td></tr>
</table></td></tr></table></body></html>"""


def card(tone: str, title: str, site: str = "", advice: str = "") -> str:
    accent, background, label = TONES[tone]
    advice_line = f'<div style="font-size:14px;color:#4a5568;padding-top:6px;">{escape(advice)}</div>' if advice else ""
    return CARD.format(
        accent=accent, background=background, font=FONT, label=label,
        site=f" · {escape(site)}" if site else "", title=escape(title), advice=advice_line,
    )


def page(tone: str, heading: str, cards: list[str]) -> str:
    return PAGE.format(accent=TONES[tone][0], font=FONT, heading=escape(heading), cards="\n".join(cards))
