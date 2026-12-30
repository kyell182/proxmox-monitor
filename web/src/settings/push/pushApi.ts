// Talking to /api/settings/push.

import { request } from '../request'

export interface Push {
  isEnabled: boolean
  /** Empty while push is off. */
  publicKey: string
  deviceCount: number
  lastError: string | null
}

const BASE = '/api/settings/push'

export const readPush = () => request<Push>(BASE)

export const switchPush = (isEnabled: boolean) => request<Push>(BASE, 'PUT', { isEnabled })

export const addDevice = (device: PushSubscriptionJSON) => request<Push>(`${BASE}/devices`, 'POST', device)

export const removeDevice = (endpoint: string) => request<Push>(`${BASE}/devices`, 'DELETE', { endpoint })

export const testPush = () => request<void>(`${BASE}/test`, 'POST')
