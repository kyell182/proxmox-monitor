"""What a new VM is told at its first start: who may log in, the network and the extra file of the administrator."""

from urllib.parse import quote


def cloud_init_settings(username: str, password: str, public_key: str, snippet: str, address: str = "ip=dhcp",
                        dns: str = "") -> dict:
    settings = {"ciuser": username, "cipassword": password, "ipconfig0": address}
    if dns:
        settings["nameserver"] = dns
    if public_key:
        # Proxmox wants the key encoded once more than the request already does.
        settings["sshkeys"] = quote(public_key, safe="")
    if snippet:
        # The snippet installs the guest agent, which tells the monitor the address of the VM.
        settings |= {"cicustom": f"vendor={snippet}", "agent": 1}
    return settings
