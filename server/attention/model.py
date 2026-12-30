"""A point of attention as the page, the screens and the alerts get it."""
from typing import Literal

from shared.api_model import ApiModel

Reason = Literal[
    "agent_offline", "node_offline", "always_on_stopped", "memory_high", "storage_high", "disk_failing", "disk_watch",
    "pool_degraded", "pool_errors", "backup_job_off", "guest_not_backed_up", "certificate_expiring", "guest_expired", "backup_old",
    # Only for e-mail rules: the page would be full of guests that are simply off.
    "guest_stopped",
]
Severity = Literal["error", "warning"]


class AttentionItem(ApiModel):
    """One thing that needs a look, with the Dutch words for it."""

    site_id: str
    site_name: str
    # Id of the guest or storage, or name of the node. Empty for a problem of the whole site.
    subject_id: str
    reason: Reason
    severity: Severity
    title: str
    advice: str
    # The tags of the guest it is about, for rules that only follow some.
    tags: list[str] = []
