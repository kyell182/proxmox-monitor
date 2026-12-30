// Talking to /api/settings/webhook.

import { request } from '../request'

export interface WebhookFields {
  url: string
  /** Empty keeps the stored one. */
  secret: string
  /** Also tell when a proposal of an AI waits for a decision. */
  tellsProposals: boolean
}

export interface Webhook extends Omit<WebhookFields, 'secret'> {
  /** Why the last message could not be delivered; null when it went well. */
  lastError: string | null
}

const BASE = '/api/settings/webhook'

export const readWebhook = () => request<Webhook | null>(BASE)

export const saveWebhook = (wanted: WebhookFields) => request<Webhook>(BASE, 'PUT', wanted)

export const deleteWebhook = () => request<void>(BASE, 'DELETE')

export const testWebhook = () => request<void>(`${BASE}/test`, 'POST')
