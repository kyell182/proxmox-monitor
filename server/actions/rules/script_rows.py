"""What the card says about a script that will run."""


def line_count(script: str) -> str:
    count = len(script.splitlines())
    return f"{count} {'regel' if count == 1 else 'regels'}"


def script_rows(script: str, explanation: str) -> list[tuple[str, str]]:
    if not script:
        return []
    rows = [("Script", line_count(script) + ", draait als root en stopt bij de eerste fout")]
    return rows + ([("Volgens de AI", explanation)] if explanation else [])
