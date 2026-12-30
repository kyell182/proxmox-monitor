// Talking to /api/settings/review.

import { request } from '../request'

export interface ReviewFields {
  enabled: boolean
  /** Empty: the address and key of the assistant. */
  url: string
  model: string
  /** Empty keeps the stored one. */
  key: string
  ownRules: string
  maxAttempts: number
}

export interface ReviewView extends Omit<ReviewFields, 'key'> {
  hasKey: boolean
  /** Set in server/.env, so only changed there. */
  modelFromEnvironment: boolean
  attemptsFromEnvironment: boolean
}

export const HIGHEST_ATTEMPTS = 10

const BASE = '/api/settings/review'

export const readReview = () => request<ReviewView | null>(BASE)

export const saveReview = (wanted: ReviewFields) => request<ReviewView>(BASE, 'PUT', wanted)

export const testReview = (wanted: ReviewFields) => request<void>(`${BASE}/test`, 'POST', wanted)
