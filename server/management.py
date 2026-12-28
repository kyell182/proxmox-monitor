"""Puts together everything that is configured in the browser: connections, agent tokens, screens and alerts."""

from pathlib import Path

from fastapi import FastAPI

from alerts.channels.mail_channel import MailChannel
from alerts.channels.mail_store import MailStore
from alerts.channels.mailer import Mailer
from alerts.planning.tracked_store import TrackedStore
from alerts.routes import router as alerts_router
from alerts.rule_store import RuleStore
from alerts.watcher import AlertWatcher
from assistant.configuration.store import AiStore
from attention.routes import router as thresholds_router
from attention.thresholds import ThresholdStore
from connections.model import ConnectionView
from connections.repository import ConnectionRepository
from connections.routes import router as connections_router
from connections.service import ConnectionService
from connections.source import ConnectionsSource
from overview.routes import router as overview_router
from push.channel import PushChannel
from push.routes import router as push_router
from push.sender import PushSender
from push.store import PushStore
from reports.agent_source import AgentSource
from reports.routes import router as agent_router
from reports.token_routes import router as token_router
from reports.token_store import TokenStore
from screens.pairing import PairingBook
from screens.pairing_routes import router as pairing_router
from screens.settings_routes import router as screen_settings_router
from screens.store import ScreenStore
from screens.view_routes import router as screen_view_router
from shared.database import Database
from shared.secret_cipher import SecretCipher, load_or_create_key
from shared.settings import ProxmoxSettings, Settings
from webhook.alert_channel import WebhookChannel
from webhook.proposal_notice import ProposalNotice
from webhook.routes import router as webhook_router
from webhook.sender import WebhookSender
from webhook.store import WebhookStore

DATABASE_FILE = "monitor.db"


def _environment_view(proxmox: ProxmoxSettings) -> ConnectionView:
    """The connection from server/.env, shown on the settings page but changed only in that file."""
    return ConnectionView(
        id=proxmox.site_id, name=proxmox.site_name, urls=[proxmox.url, *proxmox.fallback_urls],
        token_id=proxmox.token_id, ca_pem="", always_on_tag=proxmox.always_on_tag, from_environment=True,
    )


def _add_webhook(app: FastAPI, database: Database, cipher: SecretCipher, link: str) -> WebhookChannel:
    store = WebhookStore(database, cipher)
    sender = WebhookSender(store, link=link)
    app.state.webhook_store, app.state.webhook_sender = store, sender
    app.state.proposal_notice = ProposalNotice(store, sender)
    app.include_router(webhook_router)
    return WebhookChannel(store, sender)


def _add_push(app: FastAPI, database: Database, cipher: SecretCipher, link: str) -> PushChannel:
    store = PushStore(database, cipher)
    sender = PushSender(store, link=link)
    app.state.push_store, app.state.push_sender = store, sender
    app.include_router(push_router)
    return PushChannel(store, sender)


def _add_alerts(app: FastAPI, database: Database, cipher: SecretCipher, link: str) -> None:
    app.state.threshold_store = ThresholdStore(database)
    app.state.rule_store = RuleStore(database)
    app.state.mail_store = MailStore(database, cipher)
    app.state.mailer = Mailer(app.state.mail_store, link=link)
    channels = [MailChannel(app.state.mailer), _add_webhook(app, database, cipher, link),
                _add_push(app, database, cipher, link)]
    app.state.alert_watcher = AlertWatcher(app.state.rule_store, TrackedStore(database), channels)
    app.include_router(alerts_router)
    app.include_router(thresholds_router)


def add_management(app: FastAPI, settings: Settings) -> tuple[ConnectionsSource, AgentSource]:
    """Adds the settings pages and returns the two sources they feed."""
    database = Database(Path(settings.data_dir) / DATABASE_FILE)
    cipher = SecretCipher(load_or_create_key(Path(settings.key_file)))
    repository, tokens, agents = ConnectionRepository(database), TokenStore(database), AgentSource()
    environment = [_environment_view(settings.proxmox)] if settings.proxmox else []

    def taken_ids() -> set[str]:
        return {view.id for view in environment} | {stored.id for stored in repository.all()} | set(tokens.sites())

    service = ConnectionService(repository, cipher, taken_ids)
    app.state.connection_service = service
    app.state.environment_connections = environment
    app.state.token_store = tokens
    app.state.screen_store = ScreenStore(database, cipher)
    app.state.pairing_book = PairingBook()
    app.state.agent_source = agents
    app.state.ai_store = AiStore(database, cipher)
    app.state.cipher = cipher
    _add_alerts(app, database, cipher, settings.oidc.public_url if settings.oidc else "")
    for router in (connections_router, token_router, agent_router, screen_settings_router, screen_view_router, pairing_router, overview_router):
        app.include_router(router)
    return ConnectionsSource(repository, service), agents
