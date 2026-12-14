"""The borders of what an AI may ask for. Nothing outside them can even be proposed. How much within them is
allowed is set by an administrator, see `shared/action_limits.py`."""

from shared.action_limits import HIGHEST

MAX_MACHINES = HIGHEST.machines
MIN_MEMORY_MB, MAX_MEMORY_MB = 128, HIGHEST.memory_gb * 1024
MAX_CORES = HIGHEST.cores
MIN_DISK_GB, MAX_DISK_GB = 2, HIGHEST.disk_gb
MIN_PASSWORD_LENGTH = 8
# A Linux user name.
MAX_SCRIPT_LENGTH = 8000
MAX_EXPLANATION_LENGTH = 500
USERNAME_PATTERN = r"[a-z_][a-z0-9_-]{0,31}"
# Becomes part of the machine names, so it must be a valid host name.
NAME_PATTERN = r"^[a-z0-9]([a-z0-9-]{0,30}[a-z0-9])?$"
