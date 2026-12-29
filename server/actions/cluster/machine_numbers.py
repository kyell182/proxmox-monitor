"""The number of a new machine (CT or VM id). Proxmox picks the next free one, unless a person asked for
numbers of their own: then the machines of a proposal count up from the first."""

from pydantic import Field

from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.rules.planning import Refusal

LOWEST, HIGHEST = 100, 999_999_999
ROW = "Nummer"


def first_id_field():
    """For a wish. Left out: the numbers are picked by Proxmox."""
    return Field(default=None, ge=LOWEST, le=HIGHEST)


async def number_for(writer: ProxmoxWriter, first_id: int | None, position: int) -> int:
    """Asked right before the machine is made, as something else may have taken the number meanwhile."""
    if first_id is None:
        return await writer.next_id()
    await _require_free(writer, [first_id + position])
    return first_id + position


async def numbered(planned: dict, first_id: int | None, writer: ProxmoxWriter) -> dict:
    """Puts the asked numbers on a planned proposal, after seeing that they are all free."""
    if first_id is None:
        return planned
    numbers = [first_id + position for position in range(len(planned["names"]))]
    await _require_free(writer, numbers)
    planned["action"].first_id = first_id
    planned["changes"].append((ROW, str(first_id) if len(numbers) == 1 else f"{first_id} t/m {numbers[-1]}"))
    return planned


async def _require_free(writer: ProxmoxWriter, numbers: list[int]) -> None:
    taken = [str(number) for number in numbers if number > HIGHEST or not await writer.is_free(number)]
    if taken:
        raise Refusal(f"Nummer {', '.join(taken)} is niet vrij. Kies een ander eerste nummer of laat het veld leeg.")
