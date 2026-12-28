"""What the reviewer is shown of a proposal: what a person reads on the card, so never a password, an e-mail
address or what a script printed."""


def subject_of(proposal, questions: tuple[str, ...]) -> dict:
    return {
        "vragen_van_de_gebruiker": list(questions) or "onbekend: gevraagd door een programma",
        "voorstel": {
            "soort": proposal.action.kind,
            "gevraagd_via": proposal.asked_by,
            "locatie": proposal.location,
            "namen": proposal.names,
            "wijzigingen": [{"wat": label, "waarde": value} for label, value in proposal.changes],
            "waarschuwingen": proposal.warnings,
            "script": proposal.script,
        },
    }
