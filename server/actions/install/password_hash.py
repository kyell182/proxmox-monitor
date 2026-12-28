"""A password as Linux keeps it (SHA-512 crypt), so that the password itself never goes to the installer."""

import asyncio

# Present in the image of the monitor; reading from stdin keeps the password out of the process list.
COMMAND = ("openssl", "passwd", "-6", "-stdin")


async def hash_password(password: str) -> str:
    process = await asyncio.create_subprocess_exec(*COMMAND, stdin=asyncio.subprocess.PIPE,
                                                   stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL)
    output, _ = await process.communicate(password.encode() + b"\n")
    hashed = output.decode().strip()
    if process.returncode != 0 or not hashed.startswith("$6$"):
        raise RuntimeError("Het wachtwoord kon niet versleuteld worden (openssl).")
    return hashed
