import { CheckList } from '../CheckList'
import type { Location } from '../screens/screensApi'
import { DELAYS, REASONS, type RuleSettings } from './alerts'

interface RuleFieldsProps {
  fields: Omit<RuleSettings, 'recipients' | 'tags'>
  /** The fields that are typed as one line of text. */
  typed: { tags: string; recipients: string }
  locations: Location[]
  /** Whether push notifications are switched on at all. */
  hasPush: boolean
  onChange: (changes: Partial<RuleSettings>) => void
  onTyped: { tags: (text: string) => void; recipients: (text: string) => void }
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

function TagField({ value, locations, onChange }: { value: string; locations: Location[]; onChange: (text: string) => void }) {
  const known = [...new Set(locations.flatMap((location) => location.guests ?? []).flatMap((guest) => guest.tags))].sort()
  return (
    <label>
      Alleen VM's met tag (leeg = alles)
      <input value={value} placeholder={known.length > 0 ? `Bekend: ${known.join(', ')}` : 'klas-3a'} onChange={(event) => onChange(event.target.value)} />
      {value.trim() && <span className="muted">Problemen van servers, schijven en pools vallen dan buiten deze regel.</span>}
    </label>
  )
}

export function RuleFields({ fields, typed, locations, hasPush, onChange, onTyped }: RuleFieldsProps) {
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
      <TagField value={typed.tags} locations={locations} onChange={onTyped.tags} />
      <label>Naar wie (meerdere met een komma ertussen)<input value={typed.recipients} placeholder="jij@voorbeeld.be" onChange={(event) => onTyped.recipients(event.target.value)} /></label>
      <label className="inline"><input type="checkbox" checked={fields.useWebhook} onChange={(event) => onChange({ useWebhook: event.target.checked })} />Ook naar de webhook (n8n)</label>
      {hasPush && <label className="inline"><input type="checkbox" checked={fields.usePush} onChange={(event) => onChange({ usePush: event.target.checked })} />Ook als pushmelding</label>}
      <When fields={fields} onChange={onChange} />
    </>
  )
}
