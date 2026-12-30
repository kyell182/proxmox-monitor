// One alert rule in the list.

import { ConfirmButton } from '../ConfirmButton'
import { DELAYS, type Rule } from './alerts'

function summaryOf(rule: Rule): string {
  const delay = DELAYS.find((option) => option.minutes === rule.delayMinutes)?.label ?? `Na ${rule.delayMinutes} minuten`
  const sorts = `${rule.reasons.length} ${rule.reasons.length === 1 ? 'soort' : 'soorten'}`
  const tags = rule.tags.length > 0 ? `tag ${rule.tags.join(', ')}` : ''
  return [rule.recipients.join(', '), rule.useWebhook ? 'webhook' : '', rule.usePush ? 'push' : '', sorts, tags, delay.toLowerCase()].filter(Boolean).join(' · ')
}

export function RuleRow({ rule, onEdit, onDelete }: { rule: Rule; onEdit: () => void; onDelete: () => void }) {
  return (
    <li className="list-row">
      <strong>{rule.name}</strong>
      {!rule.isEnabled && <span className="chip">Uit</span>}
      {rule.recipients.length === 0 && !rule.useWebhook && !rule.usePush && <span className="chip chip--warn">Nog geen ontvanger</span>}
      <span className="muted">{summaryOf(rule)}</span>
      <span className="settings__row-end">
        <button type="button" className="small" onClick={onEdit}>Wijzigen</button>
        <ConfirmButton label="Verwijderen" question="Verwijderen?" onConfirm={onDelete} />
      </span>
    </li>
  )
}
