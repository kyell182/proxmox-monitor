"""A model can tell that it proposed or did something without having done so. What really happened is
known here, so the monitor says it itself under the answer."""

import json
import re

PROPOSING_PREFIX = "stel_"
# An answer or question like this can make someone believe that something was prepared or done.
ABOUT_CHANGES = re.compile(r"voorstel|\b(klaargezet|verwijderd|aangemaakt|afgesloten|herstart|gewijzigd|uitgevoerd)\b", re.IGNORECASE)
ASKS_FOR_CHANGE = re.compile(r"^\s*(verwijder|maak|sluit|start|stop|stel|zet|geef|herstart|installeer|voeg|haal|neem|back-?up)\b", re.IGNORECASE)
# Only the monitor writes this; a model that saw it under an earlier answer may copy it.
OWN_NOTE = "[Controle van de monitor"
CORRECTION = (f"{OWN_NOTE}] Je hebt geen gereedschap om iets voor te stellen aangeroepen, dus er is niets klaargezet. "
              "Roep het juiste gereedschap nu aan. Voorstellen kan altijd, er hoeft niets open te staan of te wachten. "
              "Of iets niet kan weet je pas als het gereedschap weigert; zeg dan wat het antwoordde.")
NOTHING = "Bij dit antwoord is niets klaargezet of uitgevoerd. Onder Voorstellen staat wat er echt gebeurd is."


class ProposalCheck:
    """Follows the tools of one answer."""

    def __init__(self) -> None:
        self._proposed: list[str] = []
        self._tried = False
        self._corrected = False

    def record(self, tool: str, result: str) -> None:
        if not tool.startswith(PROPOSING_PREFIX):
            return
        self._tried = True
        try:
            names = json.loads(result)["voorstel"]["names"]
        except (ValueError, KeyError, TypeError):  # A refusal is plain text.
            return
        self._proposed.append(f"{tool.removeprefix(PROPOSING_PREFIX).removesuffix('_voor').replace('_', ' ')}: {', '.join(names)}")

    def correction(self, question: str, answer: str) -> str | None:
        """What to send back, once, when a change was asked and claimed without even trying."""
        claimed = OWN_NOTE in answer or (ASKS_FOR_CHANGE.search(question) and ABOUT_CHANGES.search(answer))
        if self._tried or self._corrected or not claimed:
            return None
        self._corrected = True
        return CORRECTION

    def line(self, question: str, answer: str) -> str | None:
        if self._proposed:
            return f"Klaargezet onder Voorstellen ({'; '.join(self._proposed)}). Er gebeurt pas iets na goedkeuring."
        return NOTHING if ABOUT_CHANGES.search(answer) or ASKS_FOR_CHANGE.search(question) else None
