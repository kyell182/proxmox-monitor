import type { IssuedToken } from './agentsApi'

/** The lines of agent.env, filled in as far as the monitor knows them. */
export function agentEnv({ siteId, token }: IssuedToken, monitorUrl: string): string {
  return [
    `MONITOR_URL=${monitorUrl}`,
    `AGENT_TOKEN=${token}`,
    `PROXMOX_SITE_ID=${siteId}`,
    `PROXMOX_SITE_NAME=${siteId}`,
    'PROXMOX_URL=https://ADRES-VAN-PROXMOX:8006',
    'PROXMOX_TOKEN_ID=monitor@pve!agent',
    'PROXMOX_TOKEN_SECRET=',
    'PROXMOX_CA_NAME=pve-root-ca.pem',
  ].join('\n')
}
