"""The script of the administrator for a system the AI installed. The monitor offers it under a secret address,
the AI types one line it does not know the words of, and the machine reports how it went."""

from actions.install.answer_server import AnswerServer, Offer

# The output stays in the machine: the screen goes to an AI.
RUNNER = """fetch() {{ wget -qO- "$1" 2>/dev/null || curl -s "$1"; }}
file=/root/monitor-script.sh
echo "De monitor richt deze machine in. Dat kan enkele minuten duren."
if fetch {base}/script > "$file" && bash -e "$file" > /var/log/monitor-script.log 2>&1 </dev/null; then
  echo "Klaar."; ending=done
else
  echo "Mislukt, zie /var/log/monitor-script.log"; ending=failed
fi
rm -f "$file"
fetch {base}/$ending
"""
# A desktop may lack curl, a small server wget.
LINE = "(wget -qO- {base}/run || curl -s {base}/run) | sudo sh"
ENDINGS = ("done", "failed")


class ScriptRun:
    def __init__(self, server: AnswerServer, offer: Offer, base: str) -> None:
        self._server = server
        self._offer = offer
        self.command = LINE.format(base=base)

    def has_ended(self) -> bool:
        return bool(self._offer.ending)

    def has_failed(self) -> bool:
        return self._offer.ending == "failed"

    def close(self) -> None:
        self._server.forget(self._offer)


async def offer_script(url: str, server: AnswerServer, script: str) -> ScriptRun:
    offer = await server.offer(dict.fromkeys(ENDINGS, ""), "run", ENDINGS)
    base = f"{url}/{offer.token}"
    offer.files.update({"run": RUNNER.format(base=base), "script": script})
    return ScriptRun(server, offer, base)
