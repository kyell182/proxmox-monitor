"""Lets the agent carry out proposals that were approved on the monitor."""
import tempfile
from pathlib import Path

from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.guest.known_hosts import KnownHosts
from actions.guest.script_key import ScriptKey
from actions.proposal.reach import Reach
from actions.proposal.service import ActionService
from actions.proposal.store import ProposalStore
from shared.database import Database
from shared.settings import ActionSettings

DATABASE_FILE = "proposals.db"
SCRIPT_KEY_FILE = "script.key"


def build_service(settings: ActionSettings, data_dir: str = "") -> ActionService:
    """With a folder that stays, the agent remembers which machines it made and its key for scripts."""
    folder = Path(data_dir or tempfile.mkdtemp(prefix="agent-actions-"))
    database = Database(folder / DATABASE_FILE)
    reach = Reach()
    if settings.scripts:
        reach = Reach(script_key=ScriptKey(folder / SCRIPT_KEY_FILE), known_hosts=KnownHosts(database))
    return ActionService(ProxmoxWriter(settings), ProposalStore(database), reach=reach)
