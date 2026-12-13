import type { AttentionReason } from '../../attention/attention'

export const REASONS: { key: AttentionReason; label: string }[] = [
  { key: 'agent_offline', label: 'Geen meting meer' },
  { key: 'node_offline', label: 'Server onbereikbaar' },
  { key: 'always_on_stopped', label: 'Altijd-aan-VM uit' },
  { key: 'guest_stopped', label: 'VM gaat uit (ook zonder tag)' },
  { key: 'disk_failing', label: 'Schijf vervangen' },
  { key: 'disk_watch', label: 'Schijf in de gaten houden' },
  { key: 'pool_degraded', label: 'Pool niet in orde' },
  { key: 'pool_errors', label: 'Pool met datafouten' },
  { key: 'memory_high', label: 'Geheugen vol' },
  { key: 'storage_high', label: 'Opslag vol' },
  { key: 'backup_job_off', label: 'Back-upjob uit' },
  { key: 'guest_not_backed_up', label: 'Zonder back-up' },
  { key: 'certificate_expiring', label: 'Certificaat verloopt' },
  { key: 'guest_expired', label: 'Machine mag weg (tag until-)' },
  { key: 'backup_old', label: 'Dagelijkse back-up ontbreekt (tag backup-daily)' },
]

export const DELAYS = [
  { minutes: 0, label: 'Meteen' },
  { minutes: 5, label: 'Na 5 minuten' },
  { minutes: 15, label: 'Na 15 minuten' },
  { minutes: 60, label: 'Na 1 uur' },
  { minutes: 1440, label: 'Na 1 dag' },
]

export interface RuleSettings {
  name: string
  reasons: AttentionReason[]
  /** Empty means every location. */
  siteIds: string[]
  /** Empty means everything; else only problems of guests with one of these tags. */
  tags: string[]
  recipients: string[]
  delayMinutes: number
  sendResolved: boolean
  /** Also tell the webhook, next to or instead of the e-mail. */
  useWebhook: boolean
  /** Also a notification on the subscribed devices. */
  usePush: boolean
  isEnabled: boolean
}

export interface Rule extends RuleSettings {
  id: string
}

export type Security = 'starttls' | 'tls' | 'none'

export interface MailFields {
  host: string
  port: number
  security: Security
  username: string
  /** Empty keeps the stored one. */
  password: string
  sender: string
}

export interface MailServer extends Omit<MailFields, 'password'> {
  hasPassword: boolean
  /** Why the last e-mail could not be sent; null when it went well. */
  lastError: string | null
}

export interface Thresholds {
  memoryPercent: number
  storagePercent: number
}

/** Addresses or tags typed with commas or spaces between them. */
export function splitList(text: string): string[] {
  return text.split(/[\s,;]+/).filter(Boolean)
}
