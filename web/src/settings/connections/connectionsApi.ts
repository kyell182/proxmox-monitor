// Talking to /api/settings/connections.

import { request } from '../request'

const BASE = '/api/settings/connections'

export interface Connection {
  id: string
  name: string
  urls: string[]
  tokenId: string
  caPem: string
  alwaysOnTag: string
  secretReadable: boolean
  /** Set in server/.env, so it can only be changed there. */
  fromEnvironment: boolean
}

export interface ConnectionInput {
  name: string
  urls: string[]
  tokenId: string
  /** Empty when editing means: keep the stored one. */
  tokenSecret: string
  caPem: string
  alwaysOnTag: string
}

export interface CheckResult {
  ok: boolean
  message: string
}

export const listConnections = () => request<Connection[]>(BASE)

export const saveConnection = (input: ConnectionInput, id: string | null) =>
  request<Connection>(id ? `${BASE}/${id}` : BASE, id ? 'PUT' : 'POST', input)

export const deleteConnection = (id: string) => request<void>(`${BASE}/${id}`, 'DELETE')

export const checkConnection = (input: ConnectionInput, id: string | null) =>
  request<CheckResult>(id ? `${BASE}/check?connection_id=${encodeURIComponent(id)}` : `${BASE}/check`, 'POST', input)
