"""Starts the agent: `python -m agent`."""
import asyncio
import logging
import os
from pathlib import Path

from agent.actions.allowed import allowed_methods
from agent.actions.loop import CommandLoop
from agent.actions.setup import build_service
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
    tasks = [runner.run_forever()]
    service = build_service(settings.actions, settings.data_dir) if settings.actions else None
    if service:
        logging.getLogger(__name__).info("Also carries out what is approved on the monitor, in pool %s", settings.actions.pool)
        if service.reach.script_key:
            # Not a secret: it goes into authorized_keys of a container that may run scripts.
            logging.getLogger(__name__).info("Key for scripts in existing containers: %s", service.reach.script_key.public())
        tasks.append(CommandLoop(monitor, service, methods=allowed_methods(settings.switched_on)).run_forever())
    try:
        await asyncio.gather(*tasks)
    finally:
        if service:
            await service.close()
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
