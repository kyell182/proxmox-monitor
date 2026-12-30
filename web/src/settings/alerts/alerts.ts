// What an alert rule is, with the words for every kind of problem.

import type { AttentionReason } from '../../attention/attention'

export const REASONS: { key: AttentionReason; label: string; help: string }[] = [
  { key: 'agent_offline', label: 'Geen meting meer', help: 'Van een locatie komen geen cijfers meer binnen.' },
  { key: 'node_offline', label: 'Server onbereikbaar', help: 'Een Proxmox-server antwoordt niet.' },
  { key: 'always_on_stopped', label: 'Altijd-aan-machine uit', help: 'Een VM of container met de tag always-on staat uit.' },
  { key: 'guest_stopped', label: 'Machine gaat uit (ook zonder tag)', help: 'Elke VM of container die uitgaat. Dit staat niet bij de problemen op de pagina, het is alleen een melding.' },
  { key: 'disk_failing', label: 'Schijf vervangen', help: 'Een schijf is kapot aan het gaan.' },
  { key: 'disk_watch', label: 'Schijf in de gaten houden', help: 'Een schijf werkt nog, maar haar meetwaarden gaan achteruit.' },
  { key: 'pool_degraded', label: 'Pool niet in orde', help: 'Een ZFS-pool mist een schijf of werkt niet volledig.' },
  { key: 'pool_errors', label: 'Pool met datafouten', help: 'Een ZFS-pool heeft beschadigde gegevens gevonden.' },
  { key: 'memory_high', label: 'Geheugen vol', help: 'Een draaiende VM of container zit boven de geheugengrens van het blok Grenzen.' },
  { key: 'storage_high', label: 'Opslag vol', help: 'Een opslag zit boven de grens van het blok Grenzen.' },
  { key: 'backup_job_off', label: 'Back-upjob uit', help: 'Een back-upjob in Proxmox is uitgeschakeld.' },
  { key: 'guest_not_backed_up', label: 'Zonder back-up', help: 'Een VM of container zit in geen enkele back-upjob.' },
  { key: 'certificate_expiring', label: 'Certificaat verloopt', help: 'Het certificaat van een server verloopt binnen 30 dagen.' },
  { key: 'guest_expired', label: 'Machine mag weg (tag until-)', help: 'De datum in de tag until-JJJJ-MM-DD is voorbij.' },
  { key: 'backup_old', label: 'Dagelijkse back-up ontbreekt (tag backup-daily)', help: 'Een machine met de tag backup-daily had twee dagen geen gelukte back-up.' },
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
