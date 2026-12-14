import socketserver
import threading
from base64 import b64decode
from email.message import EmailMessage

import pytest

from alerts.channels.smtp import MailFailed, send_mail
from alerts.model import MailServer


class GmailLike(socketserver.StreamRequestHandler):
    """Offers two ways to log in, refuses, and hangs up at a second attempt, as Gmail does."""

    attempts: list[str] = []

    def say(self, line):
        self.wfile.write(f"{line}\r\n".encode())

    def handle(self):
        self.say("220 test")
        while line := self.rfile.readline().decode().strip():
            if line.upper().startswith("EHLO"):
                self.say("250-test")
                self.say("250 AUTH LOGIN PLAIN")
            elif line.upper().startswith("AUTH") and not self.attempts:
                self.attempts.append(b64decode(line.split()[2]).decode())
                self.say("535 refused")
            else:
                return


@pytest.fixture
def port():
    GmailLike.attempts = []
    with socketserver.ThreadingTCPServer(("127.0.0.1", 0), GmailLike) as listening:
        threading.Thread(target=listening.serve_forever, daemon=True).start()
        yield listening.server_address[1]
        listening.shutdown()


@pytest.mark.parametrize("typed, sent", [("abcd efgh ijkl mnop", "abcdefghijklmnop"), ("my own pass word", "my own pass word")])
def test_a_refused_password_says_so_after_one_attempt(port, typed, sent):
    server = MailServer(host="127.0.0.1", port=port, security="none", username="bot", password=typed, sender="bot@example.org")
    message = EmailMessage()
    with pytest.raises(MailFailed, match="weigert"):
        send_mail(server, message)
    assert GmailLike.attempts == [f"\0bot\0{sent}"]
