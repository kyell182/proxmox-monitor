from alerts.compose import alert_mail
from alerts.tracked import Tracked


def entry(title, severity="error"):
    return Tracked("home", "Thuis", "node_offline", "pve1", title, "Controleer de stroom.", 0.0, severity=severity)


def test_a_mail_has_plain_text_and_colour_and_a_name_cannot_add_markup():
    message = alert_mail("bot@example.org", ["a@example.org"], [entry("<b>pve</b> is weg")], [])
    plain, coloured = (part.get_content() for part in message.iter_parts())
    assert "<b>pve</b> is weg" in plain
    assert "&lt;b&gt;pve&lt;/b&gt;" in coloured and "<b>pve</b>" not in coloured
    assert message["From"] == "Proxmox Monitor <bot@example.org>"
