"""What a person fills in to have machines made, without an AI in between. A recipe is the same, kept by name."""

from typing import Literal

from pydantic import Field

from actions.cluster.machine_numbers import first_id_field
from actions.rules import limits
from actions.rules.balloon import minimum_memory_field
from actions.rules.tags import MAX_TAGS
from actions.rules.fixed_address import FixedAddress
from shared.api_model import ApiModel

Kind = Literal["vm", "iso", "container", "clone"]
# Starts with a letter or digit, so that a name can never be read as an option of the package manager.
PACKAGE_PATTERN = r"^[a-z0-9][a-z0-9+.\-]{0,60}$"
MAX_PACKAGES = 20
# Empty: as the image has it.
Keyboard = Literal["", "be", "fr", "nl", "us", "gb", "de"]


class Order(ApiModel):
    kind: Kind
    # The image, operating system or template, as the form lists it.
    source: str = Field(min_length=1, max_length=200)
    count: int = Field(default=1, ge=1, le=limits.MAX_MACHINES)
    name: str = Field(pattern=limits.NAME_PATTERN)
    memory_mb: int | None = Field(default=None, ge=limits.MIN_MEMORY_MB, le=limits.MAX_MEMORY_MB)
    cores: int | None = Field(default=None, ge=1, le=limits.MAX_CORES)
    # VMs only: how far ballooning may take the memory down.
    minimum_memory_mb: int | None = minimum_memory_field()
    disk_gb: int | None = Field(default=None, ge=limits.MIN_DISK_GB, le=limits.MAX_DISK_GB)
    vlan: int | None = Field(default=None, ge=1, le=4094)
    start: bool = True
    # Left out: Proxmox picks the numbers.
    first_id: int | None = first_id_field()
    tags: list[str] = Field(default=[], max_length=MAX_TAGS)
    # Not for an ISO that is walked through by hand. Left out: DHCP, or as the template has it.
    fixed_address: FixedAddress | None = None
    # Containers only.
    nesting: bool = True
    packages: list[str] = Field(default=[], max_length=MAX_PACKAGES)
    script: str = Field(default="", max_length=limits.MAX_SCRIPT_LENGTH)
    keyboard: Keyboard = ""
    # An ISO installs by itself instead of being walked through.
    auto: bool = False
    # An AI installs from the ISO by looking at the screen, and what the person wants on top.
    by_ai: bool = False
    desktop: bool = False
    ssh: bool = False
    hints: str = Field(default="", max_length=500)
    # A school exercise: the errors in the script are meant. Only when an administrator allows that.
    exercise: bool = False
