"""Puts a template in an e-mail, as plain text and coloured."""

from email.message import EmailMessage
from email.utils import formataddr

from alerts.mails import problem_template, test_template
from alerts.planning.news import News


def _message(sender: str, recipients: list[str], subject: str, body: str, coloured: str) -> EmailMessage:
    message = EmailMessage()
    message["From"] = formataddr((problem_template.PREFIX, sender))
    message["To"] = ", ".join(recipients)
    # A name from Proxmox must not be able to add a line to the headers.
    message["Subject"] = " ".join(subject.split())
    message.set_content(body)
    # Mail programs show this one; the plain text stays for those that cannot.
    message.add_alternative(coloured, subtype="html")
    return message


def alert_mail(sender: str, recipients: list[str], news: News) -> EmailMessage:
    return _message(sender, recipients, problem_template.subject(news), problem_template.plain(news), problem_template.coloured(news))


def test_mail(sender: str, recipient: str, link: str = "") -> EmailMessage:
    subject = f"{problem_template.PREFIX}: testmail"
    return _message(sender, [recipient], subject, test_template.plain(link), test_template.coloured(link))
