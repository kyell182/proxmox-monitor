from alerts.mails.compose import alert_mail, test_mail as make_test_mail
from alerts.mails.wording import duration
from alerts.planning.news import News
from alerts.planning.tracked import Tracked


def entry(title, severity="error", site="Thuis", first_seen=0.0, gone_since=None):
    return Tracked("home", site, "node_offline", title, title, "Controleer de stroom.", first_seen, severity=severity, gone_since=gone_since)


def parts(message):
    return (part.get_content() for part in message.iter_parts())


def test_a_mail_has_plain_text_and_colour_and_a_name_cannot_add_markup():
    message = alert_mail("bot@example.org", ["a@example.org"], News([entry("<b>pve</b> is weg")], [], 600.0))
    plain, coloured = parts(message)
    assert "<b>pve</b> is weg (al 10 min)" in plain
    assert "&lt;b&gt;pve&lt;/b&gt;" in coloured and "<b>pve</b>" not in coloured
    assert message["From"] == "Proxmox Monitor <bot@example.org>"


def test_problems_are_grouped_per_location_with_the_serious_ones_first():
    news = News(
        [entry("Waarschuwing daar", "warning", "School"), entry("Ernstig thuis")],
        [entry("Weer goed", site="School", gone_since=7200.0)],
        9000.0,
        "https://monitor.example.org",
    )
    message = alert_mail("bot@example.org", ["a@example.org"], news)
    plain, coloured = parts(message)
    assert message["Subject"] == "Proxmox Monitor: 2 problemen, 1 opgelost"
    assert plain.index("THUIS") < plain.index("SCHOOL")
    assert "Opgelost: Weer goed (duurde 2 uur)" in plain
    assert 'href="https://monitor.example.org"' in coloured and "1 waarschuwing" in coloured


def test_without_an_address_there_is_no_button_and_the_test_mail_shows_an_example():
    plain, coloured = parts(make_test_mail("bot@example.org", "a@example.org"))
    assert "Open de monitor" not in plain + coloured
    assert "er is niets aan de hand" in coloured


def test_durations_read_naturally():
    assert [duration(seconds) for seconds in (10, 3000, 7200, 3 * 86_400)] == ["1 min", "50 min", "2 uur", "3 dagen"]
