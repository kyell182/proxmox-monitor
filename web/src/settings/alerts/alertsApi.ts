// Talking to /api/settings/alerts.

import { request } from '../request'
import type { MailFields, MailServer, Rule, RuleSettings, Thresholds } from './alerts'

const BASE = '/api/settings/alerts'
const THRESHOLDS = '/api/settings/thresholds'

export const readMail = () => request<MailServer | null>(`${BASE}/mail`)

export const saveMail = (wanted: MailFields) => request<MailServer>(`${BASE}/mail`, 'PUT', wanted)

export const sendTestMail = (recipient: string) => request<void>(`${BASE}/mail/test`, 'POST', { recipient })

export const listRules = () => request<Rule[]>(`${BASE}/rules`)

export const saveRule = (wanted: RuleSettings, id: string | null) =>
  request<Rule>(id ? `${BASE}/rules/${id}` : `${BASE}/rules`, id ? 'PUT' : 'POST', wanted)

export const deleteRule = (id: string) => request<void>(`${BASE}/rules/${id}`, 'DELETE')

export const readThresholds = () => request<Thresholds>(THRESHOLDS)

export const saveThresholds = (wanted: Thresholds) => request<Thresholds>(THRESHOLDS, 'PUT', wanted)
