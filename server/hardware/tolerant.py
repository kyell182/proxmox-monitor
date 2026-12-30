"""Lets one failing part of the hardware not take the rest with it."""
import logging
from typing import Awaitable

logger = logging.getLogger(__name__)


async def or_nothing(answer: Awaitable, nothing, what: str):
    """One thing the token may not see, or that this server does not have, must not hide the rest."""
    try:
        return await answer
    except Exception as error:
        logger.warning("Reading %s failed: %s", what, error)
        return nothing
