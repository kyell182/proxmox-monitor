"""The borders of what an AI may ask for. Nothing outside them can even be proposed."""

MAX_MACHINES = 20
MIN_MEMORY_MB, MAX_MEMORY_MB = 128, 8192
MAX_CORES = 4
MIN_DISK_GB, MAX_DISK_GB = 2, 64
MIN_PASSWORD_LENGTH = 8
# A Linux user name.
MAX_SCRIPT_LENGTH = 8000
MAX_EXPLANATION_LENGTH = 500
USERNAME_PATTERN = r"[a-z_][a-z0-9_-]{0,31}"
# Becomes part of the machine names, so it must be a valid host name.
NAME_PATTERN = r"^[a-z0-9]([a-z0-9-]{0,30}[a-z0-9])?$"
