#!/usr/bin/env python3
"""Counts on a Proxmox host how much goes from one guest to another and reports it to the monitor.

Only the sender and receiver address of a frame are counted, never its contents, and no traffic is
changed or blocked. Only pairs of two guests leave this machine. Standard library only.

    python3 flow_collector.py install     # as a service; asks for the address and the token
    python3 flow_collector.py uninstall
    python3 flow_collector.py run         # in the foreground, with MONITOR_URL and AGENT_TOKEN set
"""
import getpass
import glob
import json
import os
import re
import shutil
import signal
import socket
import ssl
import subprocess
import sys
import time
import urllib.request
from urllib.parse import urlparse

TABLE = "proxmox_monitor"
INTERVAL_SECONDS = 10
CONFIG_GLOBS = {"lxc": "/etc/pve/nodes/*/lxc/*.conf", "qemu": "/etc/pve/nodes/*/qemu-server/*.conf"}
MAC = re.compile(r"(?:hwaddr|virtio|e1000|e1000e|vmxnet3|rtl8139)=([0-9A-Fa-f:]{17})")
INSTALLED = "/usr/local/lib/proxmox-monitor/flow_collector.py"
SETTINGS_FILE = "/etc/proxmox-monitor-flows.env"
UNIT_FILE = "/etc/systemd/system/proxmox-monitor-flows.service"
UNIT = f"""[Unit]
Description=Proxmox Monitor: traffic between guests
After=network-online.target

[Service]
EnvironmentFile={SETTINGS_FILE}
ExecStart=/usr/bin/python3 {INSTALLED} run
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
"""
# Counting on the vmbr bridges only: the extra firewall bridges would count every frame again.
RULES = f"""table bridge {TABLE} {{
  set pairs {{ type ether_addr . ether_addr; size 65535; flags dynamic, timeout; timeout 10m; }}
  chain forward {{
    type filter hook forward priority 0; policy accept;
    meta ibrname "vmbr*" update @pairs {{ ether saddr . ether daddr counter }}
  }}
}}
"""


def guest_macs(globs=CONFIG_GLOBS):
    """Network card address -> guest id as the monitor knows it, such as lxc/101."""
    guests = {}
    for kind, pattern in globs.items():
        for path in glob.glob(pattern):
            with open(path, encoding="utf-8", errors="replace") as config:
                current = config.read().split("\n[")[0]  # snapshots follow in [sections]
            vmid = os.path.splitext(os.path.basename(path))[0]
            guests.update({mac.lower(): f"{kind}/{vmid}" for mac in MAC.findall(current)})
    return guests


def parse_counters(listing):
    """The JSON of `nft -j list set` -> {(source address, target address): bytes}."""
    found = next(item["set"] for item in listing["nftables"] if "set" in item)
    counters = {}
    for element in found.get("elem", []):
        entry = element["elem"]
        source, target = entry["val"]["concat"]
        counters[(source.lower(), target.lower())] = entry["counter"]["bytes"]
    return counters


def flows_between_guests(previous, current, guests, seconds):
    totals = {}
    for pair, size in current.items():
        source, target = guests.get(pair[0]), guests.get(pair[1])
        before = previous.get(pair, 0)
        sent = size - before if size >= before else size
        if source and target and source != target and sent > 0:
            totals[(source, target)] = totals.get((source, target), 0) + sent
    return [{"source": source, "target": target, "bitsPerSecond": sent * 8 / seconds} for (source, target), sent in totals.items()]


def check_url(url):
    """The token travels with every request, so plain http is only accepted on this very machine."""
    parsed = urlparse(url)
    if parsed.scheme == "https" or (parsed.scheme == "http" and parsed.hostname in ("localhost", "127.0.0.1")):
        return url.rstrip("/")
    raise SystemExit("MONITOR_URL must start with https:// (http is only allowed for localhost)")


def nft(*arguments, text=None):
    result = subprocess.run(["nft", *arguments], input=text, check=False, capture_output=True, text=True)
    if result.returncode:
        raise SystemExit(f"nft {' '.join(arguments)} mislukt: {result.stderr.strip()}")
    return result.stdout


def remove_table():
    subprocess.run(["nft", "delete", "table", "bridge", TABLE], check=False, capture_output=True)


def read_counters():
    return parse_counters(json.loads(nft("-j", "list", "set", "bridge", TABLE, "pairs")))


def send(url, token, context, flows):
    body = json.dumps({"node": socket.gethostname(), "flows": flows}).encode()
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    request = urllib.request.Request(f"{url}/api/agent/flows", data=body, headers=headers)
    with urllib.request.urlopen(request, timeout=10, context=context):
        pass


def report_forever(url, token, context, give_up_after):
    previous, failures = {}, 0
    while True:
        time.sleep(INTERVAL_SECONDS)
        current = read_counters()
        flows = flows_between_guests(previous, current, guest_macs(), INTERVAL_SECONDS)
        previous = current
        try:
            send(url, token, context, flows)
            failures = 0
            print(f"{len(flows)} stromen tussen gasten verstuurd", flush=True)
        except OSError as error:
            failures += 1
            print(f"Versturen mislukt: {error}", flush=True)
        if give_up_after and failures >= give_up_after:
            raise SystemExit("De monitor is niet bereikbaar; gestopt")


def run():
    url = check_url(os.environ.get("MONITOR_URL", ""))
    token = os.environ.get("AGENT_TOKEN") or getpass.getpass("Token van de locatie: ")
    context = ssl.create_default_context(cafile=os.environ.get("MONITOR_CA_FILE") or None)
    give_up_after = int(os.environ.get("GIVE_UP_AFTER", "0"))
    for stop in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(stop, lambda *_: sys.exit(0))
    remove_table()
    nft("-f", "-", text=RULES)
    try:
        report_forever(url, token, context, give_up_after)
    finally:
        remove_table()


def install():
    url = check_url(input("Adres van de monitor (https://...): ").strip())
    token = getpass.getpass("Token van de locatie: ").strip()
    os.makedirs(os.path.dirname(INSTALLED), exist_ok=True)
    shutil.copyfile(os.path.abspath(__file__), INSTALLED)
    with os.fdopen(os.open(SETTINGS_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as settings:
        settings.write(f"MONITOR_URL={url}\nAGENT_TOKEN={token}\n")
        if os.environ.get("MONITOR_CA_FILE"):  # a company CA has to be known to the service too
            settings.write(f"MONITOR_CA_FILE={os.environ['MONITOR_CA_FILE']}\n")
    with open(UNIT_FILE, "w", encoding="utf-8") as unit:
        unit.write(UNIT)
    subprocess.run(["systemctl", "daemon-reload"], check=True)
    subprocess.run(["systemctl", "enable", "--now", "proxmox-monitor-flows"], check=True)
    print("Geinstalleerd. Volgen met: journalctl -fu proxmox-monitor-flows")


def uninstall():
    subprocess.run(["systemctl", "disable", "--now", "proxmox-monitor-flows"], check=False)
    for path in (UNIT_FILE, SETTINGS_FILE, INSTALLED):
        if os.path.exists(path):
            os.remove(path)
    subprocess.run(["systemctl", "daemon-reload"], check=False)
    remove_table()
    print("Verwijderd.")


if __name__ == "__main__":
    commands = {"run": run, "install": install, "uninstall": uninstall}
    if len(sys.argv) != 2 or sys.argv[1] not in commands:
        raise SystemExit(__doc__)
    try:
        commands[sys.argv[1]]()
    except KeyboardInterrupt:
        pass
