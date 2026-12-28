"""What the card says about a script that will run."""


def script_rows(script: str, explanation: str) -> list[tuple[str, str]]:
    if not script:
        return []
    rows = [("Script", f"{len(script.splitlines())} regels, draait als root en stopt bij de eerste fout")]
    return rows + ([("Volgens de AI", explanation)] if explanation else [])
