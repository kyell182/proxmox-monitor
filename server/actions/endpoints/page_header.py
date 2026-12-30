"""Keeps other websites from using the session of a logged in administrator."""
from fastapi import Header, HTTPException


def from_our_page(x_requested_by: str = Header(default="")) -> None:
    """A form on another website cannot set this header."""
    if x_requested_by != "proxmox-monitor":
        raise HTTPException(status_code=403, detail="Alleen vanaf de eigen webpagina.")
