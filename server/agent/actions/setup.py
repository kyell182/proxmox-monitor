import tempfile
from pathlib import Path

from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.proposal.service import ActionService
from actions.proposal.store import ProposalStore
from shared.database import Database
from shared.settings import ActionSettings


def build_service(settings: ActionSettings) -> ActionService:
    """Proposals wait ten minutes at most and the monitor keeps the log, so nothing has to survive a restart."""
    database = Database(Path(tempfile.mkdtemp(prefix="agent-actions-")) / "proposals.db")
    return ActionService(ProxmoxWriter(settings), ProposalStore(database))
