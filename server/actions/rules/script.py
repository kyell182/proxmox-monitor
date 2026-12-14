"""A script an AI proposes. What a person reads on the screen has to be exactly what will run."""

from actions.rules import limits
from actions.rules.planning import Refusal


def clean_script(text: str) -> str:
    script = text.replace("\r\n", "\n").strip()
    if len(script) > limits.MAX_SCRIPT_LENGTH:
        raise Refusal(f"Het script is langer dan {limits.MAX_SCRIPT_LENGTH} tekens.")
    # Invisible characters can make a script look different from what it does.
    if not all(char in "\n\t" or char.isprintable() for char in script):
        raise Refusal("Het script bevat onzichtbare tekens of stuurtekens.")
    return f"{script}\n" if script else ""


def clean_explanation(text: str) -> str:
    return "".join(char for char in " ".join(text.split()) if char.isprintable())[:limits.MAX_EXPLANATION_LENGTH]
