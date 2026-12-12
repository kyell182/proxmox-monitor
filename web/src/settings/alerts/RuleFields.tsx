import { CheckList } from '../CheckList'
import { DELAYS, REASONS, type RuleSettings } from './alerts'

interface RuleFieldsProps {
  fields: Omit<RuleSettings, 'recipients'>
  recipients: string
  locations: { id: string; name: string }[]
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
      <label className="inline"><input type="checkbox" checked={fields.sendResolved} onChange={(event) => onChange({ sendResolved: event.target.checked })} />Ook mailen als het opgelost is</label>
      <label className="inline"><input type="checkbox" checked={fields.isEnabled} onChange={(event) => onChange({ isEnabled: event.target.checked })} />Regel staat aan</label>
    </>
  )
}

export function RuleFields({ fields, recipients, locations, onChange, onRecipients }: RuleFieldsProps) {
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
      <label>Naar wie (meerdere met een komma ertussen)<input value={recipients} placeholder="jij@voorbeeld.be" onChange={(event) => onRecipients(event.target.value)} /></label>
      <When fields={fields} onChange={onChange} />
    </>
  )
}
