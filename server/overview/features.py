"""Tells the settings page which features are on, and how to turn on the others. Never a value."""
from starlette.datastructures import State

from shared.api_model import ApiModel


class Feature(ApiModel):
    title: str
    is_on: bool
    # What it does when on; how to turn it on when off.
    note: str


def _feature(title: str, is_on: bool, when_on: str, how: str) -> Feature:
    return Feature(title=title, is_on=is_on, note=when_on if is_on else how)


def _actions(state: State) -> list[Feature]:
    settings = state.settings.actions
    is_on = getattr(state, "actions", None) is not None
    how = "Zet eerst de login aan." if settings and not state.settings.oidc else "Zet ACTIONS_TOKEN_ID en ACTIONS_TOKEN_SECRET in server/.env."
    return [
        _feature("AI-opdrachten", is_on, "Een AI kan voorstellen doen; een beheerder keurt ze goed.", how),
        _feature("Controle door een tweede AI", is_on and state.review_gate.setting.is_on(),
                 "Elk voorstel wordt gecontroleerd voor een beheerder beslist.",
                 "Zet AI-opdrachten aan en kies onder Instellingen → AI een model (of REVIEW_MODEL)."),
        _feature("Scripts in containers", is_on and settings.scripts, "Een AI kan een script voorstellen.",
                 "Zet AI-opdrachten aan en ACTIONS_SCRIPTS=on in server/.env."),
        _feature("VLAN's voorstellen", is_on and bool(state.actions.writer.vlans), "Alleen naar de toegelaten VLAN's.",
                 "Zet AI-opdrachten aan en vul de VLAN's in onder Instellingen → AI (of ACTIONS_VLANS)."),
        _feature("Back-ups voorstellen", is_on and bool(settings.backup_storage), "Naar de opslag uit ACTIONS_BACKUP_STORAGE.",
                 "Zet AI-opdrachten aan en ACTIONS_BACKUP_STORAGE in server/.env."),
    ]


def features_of(state: State) -> list[Feature]:
    assistant = getattr(state, "assistant", None)
    return [
        _feature("Login", state.settings.oidc is not None, "Alleen wie inlogt kan de pagina zien.",
                 "Zonder login is iedereen beheerder. Zet OIDC_ISSUER in .env."),
        _feature("Assistent", bool(assistant and assistant.settings()), "Vragen stellen in de webpagina.",
                 "Vul op het tabblad AI een model in."),
        *_actions(state),
        _feature("Claude en andere programma's", bool(state.settings.read_key), "Lezen met de sleutel uit READ_KEY, ook via /mcp.",
                 "Zet READ_KEY in server/.env."),
        _feature("E-mail", state.mail_store.view() is not None, "Meldregels met een ontvanger sturen mail.",
                 "Vul op het tabblad E-mail en webhook de mailserver in."),
        _feature("Webhook (n8n)", state.webhook_store.view() is not None, "Meldregels en voorstellen kunnen n8n aanroepen.",
                 "Vul op het tabblad E-mail en webhook het adres in."),
        _feature("Pushmeldingen", state.push_store.is_enabled(), "Meldregels kunnen een melding op telefoon of pc geven.",
                 "Zet ze op het tabblad E-mail en webhook aan."),
    ]
