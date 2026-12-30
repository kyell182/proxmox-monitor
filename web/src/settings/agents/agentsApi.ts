// Talking to /api/settings/agents.

import { request } from '../request'

const BASE = '/api/settings/agents'

export interface Agent {
  siteId: string
  createdAt: number
  /** Null when it has not reported since the server started. */
  secondsSinceReport: number | null
  /** It also carries out what is approved here. */
  canAct: boolean
}

export interface IssuedToken {
  siteId: string
  token: string
}

export const listAgents = () => request<Agent[]>(BASE)

export const createAgentToken = (siteId: string) => request<IssuedToken>(BASE, 'POST', { siteId })

export const revokeAgentToken = (siteId: string) => request<void>(`${BASE}/${siteId}`, 'DELETE')
