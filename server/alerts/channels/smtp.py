"""The conversation with a mail server, and Dutch words for what can go wrong."""
import re
import smtplib
import ssl
from email.message import EmailMessage

from alerts.model import MailServer

TIMEOUT_SECONDS = 20
# Google shows an app password in four groups; the spaces are not part of it.
GROUPED_APP_PASSWORD = re.compile(r"^(?:[a-z]{4}\s){3}[a-z]{4}$")
# Some providers just hang up on a login they do not accept, instead of saying why.
HUNG_UP = "De mailserver verbrak de verbinding. Meestal klopt de gebruikersnaam of het wachtwoord niet bij deze mailserver"


class MailFailed(Exception):
    """The e-mail did not leave; the message says why, in Dutch."""


def _open(server: MailServer, context: ssl.SSLContext) -> smtplib.SMTP:
    if server.security == "tls":
        return smtplib.SMTP_SSL(server.host, server.port, timeout=TIMEOUT_SECONDS, context=context)
    return smtplib.SMTP(server.host, server.port, timeout=TIMEOUT_SECONDS)


def _password(server: MailServer) -> str:
    if GROUPED_APP_PASSWORD.match(server.password.strip()):
        return "".join(server.password.split())
    return server.password


def _log_in(smtp: smtplib.SMTP, server: MailServer) -> None:
    """One attempt where possible. `login` tries a second method after a refusal, and Gmail then
    hangs up, which hides that the password was wrong."""
    smtp.ehlo_or_helo_if_needed()
    if "PLAIN" not in smtp.esmtp_features.get("auth", "").split():
        smtp.login(server.username, _password(server))
        return
    smtp.user, smtp.password = server.username, _password(server)
    smtp.auth("PLAIN", smtp.auth_plain)


def send_mail(server: MailServer, message: EmailMessage) -> None:
    """Blocks until the mail server took it; run it in a thread."""
    context = ssl.create_default_context()
    try:
        with _open(server, context) as smtp:
            if server.security == "starttls":
                smtp.starttls(context=context)
            if server.username:
                _log_in(smtp, server)
            smtp.send_message(message)
    except smtplib.SMTPAuthenticationError as error:
        raise MailFailed("De mailserver weigert de gebruikersnaam of het wachtwoord") from error
    except smtplib.SMTPServerDisconnected as error:
        raise MailFailed(HUNG_UP) from error
    except (smtplib.SMTPException, OSError, ValueError) as error:
        raise MailFailed(f"Versturen lukt niet: {error}") from error
