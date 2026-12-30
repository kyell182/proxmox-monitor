// The fields of an alert rule.

import { CheckList } from '../CheckList'
import type { Location } from '../screens/screensApi'
import { DELAYS, REASONS, type RuleSettings } from './alerts'
import { TagPicker } from './TagPicker'

interface RuleFieldsProps {
  fields: Omit<RuleSettings, 'recipients'>
  /** Typed as one line of text. */
  recipients: string
  locations: Location[]
  /** Whether push notifications are switched on at all. */
  hasPush: boolean
  onChange: (changes: Partial<RuleSettings>) => void
  onRecipients: (text: string) => void
}

function When({ fields, onChange }: Pick<RuleFieldsProps, 'fields' | 'onChange'>) {
  return (
    <>
      <label>
        Na hoe lang
        <select value={fields.delayMinutes} onChange={(event) => onChange({ delayMinutes: Number(event.target.value) })}>
          {DELAYS.map(({ minutes, label }) => <option key={minutes} value={minutes}>{label}</option>)}
        </select>
      </label>
      <label className="inline"><input type="checkbox" checked={fields.sendResolved} onChange={(event) => onChange({ sendResolved: event.target.checked })} />Ook melden als het opgelost is</label>
      <label className="inline"><input type="checkbox" checked={fields.isEnabled} onChange={(event) => onChange({ isEnabled: event.target.checked })} />Regel staat aan</label>
    </>
  )
}

export function RuleFields({ fields, recipients, locations, hasPush, onChange, onRecipients }: RuleFieldsProps) {
  const guests = locations.flatMap((location) => location.guests ?? [])
  const known = [...new Set(guests.flatMap((guest) => guest.tags))].sort()
  return (
    <>
      <label>Naam<input required maxLength={60} value={fields.name} placeholder="Schijven en pools" onChange={(event) => onChange({ name: event.target.value })} /></label>
      <CheckList legend="Wat" options={REASONS} chosen={fields.reasons} onChange={(reasons) => onChange({ reasons })} />
      <CheckList
        legend="Welke locaties (niets aangevinkt = allemaal)"
        options={locations.map((location) => ({ key: location.id, label: location.name }))}
        chosen={fields.siteIds}
        onChange={(siteIds) => onChange({ siteIds })}
      />
      <TagPicker chosen={fields.tags} known={known} onChange={(tags) => onChange({ tags })} />
      <label>Naar wie (meerdere met een komma ertussen)<input value={recipients} placeholder="jij@voorbeeld.be" onChange={(event) => onRecipients(event.target.value)} /></label>
      <label className="inline"><input type="checkbox" checked={fields.useWebhook} onChange={(event) => onChange({ useWebhook: event.target.checked })} />Ook naar de webhook (n8n)</label>
      {hasPush && <label className="inline"><input type="checkbox" checked={fields.usePush} onChange={(event) => onChange({ usePush: event.target.checked })} />Ook als pushmelding</label>}
      <When fields={fields} onChange={onChange} />
    </>
  )
}
