import type { RuleSettings } from './alerts'

/** A ready-made rule: only the receiver is left to fill in. */
export interface RuleTemplate {
  description: string
  rule: Pick<RuleSettings, 'name' | 'reasons' | 'delayMinutes' | 'sendResolved'>
}

export const SERIOUS: RuleTemplate = {
  description: 'Wat meteen iemand nodig heeft: een server of meting valt weg, een altijd-aan-machine staat uit, een schijf of pool gaat stuk.',
  rule: {
    name: 'Ernstige problemen',
    reasons: ['agent_offline', 'node_offline', 'always_on_stopped', 'disk_failing', 'pool_degraded', 'pool_errors'],
    delayMinutes: 5,
    sendResolved: true,
  },
}

export const TEMPLATES: RuleTemplate[] = [
  SERIOUS,
  {
    description: 'Alles over de hardware van de opslag, meteen.',
    rule: { name: 'Schijven en pools', reasons: ['disk_failing', 'disk_watch', 'pool_degraded', 'pool_errors'], delayMinutes: 0, sendResolved: true },
  },
  {
    description: "Een back-upjob die uit staat of machines zonder back-up. Pas na een dag, zodat een nieuwe machine eerst in een job kan.",
    rule: { name: 'Back-ups', reasons: ['backup_job_off', 'guest_not_backed_up'], delayMinutes: 1440, sendResolved: false },
  },
  {
    description: 'Geheugen of opslag boven de grens, als dat een uur blijft duren.',
    rule: { name: 'Raakt vol', reasons: ['memory_high', 'storage_high'], delayMinutes: 60, sendResolved: true },
  },
  {
    description: "Elke VM of container die uitgaat. Kies hieronder een tag (bv. van een project), anders komt er een mail voor iedere machine.",
    rule: { name: 'Machine gaat uit', reasons: ['guest_stopped'], delayMinutes: 5, sendResolved: true },
  },
  {
    description: 'Alle problemen die de pagina toont, na een kwartier.',
    rule: {
      name: 'Alles',
      reasons: [...SERIOUS.rule.reasons, 'disk_watch', 'memory_high', 'storage_high', 'backup_job_off', 'guest_not_backed_up', 'certificate_expiring', 'guest_expired', 'backup_old'],
      delayMinutes: 15,
      sendResolved: true,
    },
  },
]
