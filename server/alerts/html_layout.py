"""The coloured version of an e-mail. Mail programs only understand tables and styles on the element itself."""

from html import escape

# Accent, background, label and sign of a card, per kind of news.
TONES = {
    "error": ("#c62f3f", "#fdecee", "Ernstig", "&#10006;"),
    "warning": ("#a86a00", "#fff5e0", "Waarschuwing", "&#9888;"),
    "solved": ("#137a45", "#e8f7ef", "Opgelost", "&#10004;"),
}
FONT = "font-family:Segoe UI,Arial,sans-serif;"

CARD = """<tr><td style="padding:0 24px 12px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:{background};border-left:5px solid {accent};border-radius:8px;">
<tr><td style="padding:14px 16px;{font}">
<div style="font-size:12px;font-weight:700;color:{accent};">{sign} {label}{when}</div>
<div style="font-size:17px;font-weight:700;color:#14213d;padding-top:4px;">{title}</div>
{advice}</td></tr></table></td></tr>"""

ADVICE = """<div style="font-size:14px;line-height:20px;color:#3d485c;padding-top:8px;"><strong>Wat je kunt doen:</strong> {advice}</div>"""

LOCATION = """<tr><td style="padding:8px 24px 10px;font-size:13px;font-weight:700;letter-spacing:1px;text-transform:uppercase;color:#566179;{font}">{name}</td></tr>"""

CHIP = """<span style="display:inline-block;margin:0 6px 6px 0;padding:4px 12px;border-radius:999px;background:{background};color:{accent};font-size:13px;font-weight:700;">{sign} {text}</span>"""

BUTTON = """<tr><td style="padding:8px 24px 4px;{font}"><a href="{link}" style="display:inline-block;padding:12px 22px;border-radius:8px;background:#0e7490;color:#ffffff;font-size:14px;font-weight:700;text-decoration:none;">Open de monitor</a></td></tr>"""

PAGE = """<!doctype html>
<html lang="nl"><body style="margin:0;padding:0;background:#eef1f6;">
<div style="display:none;max-height:0;overflow:hidden;">{preview}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#eef1f6;"><tr><td align="center" style="padding:24px 12px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:600px;background:#ffffff;border-radius:12px;overflow:hidden;">
<tr><td style="background:#0b1426;padding:22px 24px;border-bottom:4px solid {accent};{font}">
<div style="font-size:12px;font-weight:700;letter-spacing:2px;color:#22d3ee;">PROXMOX MONITOR</div>
<div style="font-size:23px;line-height:29px;font-weight:700;color:#ffffff;padding-top:6px;">{heading}</div></td></tr>
<tr><td style="padding:16px 24px 8px;{font}">{chips}</td></tr>
{rows}
<tr><td style="padding:14px 24px 20px;font-size:12px;color:#6b7690;{font}">Deze mail komt van je meldregels. Pas ze aan in de monitor onder Instellingen.</td></tr>
</table></td></tr></table></body></html>"""


def card(tone: str, title: str, when: str = "", advice: str = "") -> str:
    accent, background, label, sign = TONES[tone]
    return CARD.format(
        accent=accent, background=background, font=FONT, label=label, sign=sign,
        when=f" · {escape(when)}" if when else "", title=escape(title),
        advice=ADVICE.format(advice=escape(advice)) if advice else "",
    )


def location(name: str) -> str:
    return LOCATION.format(font=FONT, name=escape(name))


def chip(tone: str, text: str) -> str:
    accent, background, _, sign = TONES[tone]
    return CHIP.format(accent=accent, background=background, sign=sign, text=escape(text))


def button(link: str) -> str:
    return BUTTON.format(font=FONT, link=escape(link)) if link else ""


def page(tone: str, heading: str, preview: str, chips: list[str], rows: list[str]) -> str:
    return PAGE.format(
        accent=TONES[tone][0], font=FONT, heading=escape(heading), preview=escape(preview),
        chips="".join(chips), rows="\n".join(rows),
    )
