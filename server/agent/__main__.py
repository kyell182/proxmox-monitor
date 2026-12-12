import asyncio
import logging
import os
from pathlib import Path

from agent.monitor_client import MonitorClient
from agent.runner import AgentRunner
from agent.settings import load_agent_settings
from proxmox.client import ProxmoxClient
from proxmox.proxmox_source import ProxmoxSource
from shared.settings import read_env_file


async def run() -> None:
    env = {**read_env_file(Path(".env")), **os.environ}
    settings = load_agent_settings(env)
    proxmox = ProxmoxClient(settings.proxmox)
    monitor = MonitorClient(settings.monitor_url, settings.token, settings.monitor_ca_file)
    runner = AgentRunner(ProxmoxSource(settings.proxmox, proxmox), monitor, settings.interval_seconds, settings.history_seconds)
    logging.getLogger(__name__).info("Agent started: %s reports to %s", settings.proxmox.site_id, settings.monitor_url)
    try:
        await runner.run_forever()
    finally:
        await proxmox.close()
        await monitor.close()


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    # httpx logs every request at INFO, including the address of the Proxmox.
    logging.getLogger("httpx").setLevel(logging.WARNING)
    try:
        asyncio.run(run())
    except KeyboardInterrupt:
        pass
    except ValueError as error:
        raise SystemExit(f"Settings are not complete: {error}")


if __name__ == "__main__":
    main()
