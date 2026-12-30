// Talking to /api/settings/ai.

import { request } from '../request'

export interface AiFields {
  url: string
  model: string
  /** Empty keeps the stored one. */
  key: string
}

export interface AiModel {
  url: string
  model: string
  hasKey: boolean
  /** Set in server/.env, so only changed there. */
  fromEnvironment: boolean
}

const BASE = '/api/settings/ai'

export const readAi = () => request<AiModel | null>(BASE)

export const saveAi = (wanted: AiFields) => request<AiModel>(BASE, 'PUT', wanted)

export const deleteAi = () => request<void>(BASE, 'DELETE')

export const testAi = (wanted: AiFields) => request<void>(`${BASE}/test`, 'POST', wanted)
