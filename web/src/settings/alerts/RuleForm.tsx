import { useState, type FormEvent } from 'react'
import { splitAddresses, type Rule, type RuleSettings } from './alerts'
import { saveRule } from './alertsApi'
import { RuleFields } from './RuleFields'

const NEW_RULE: RuleSettings = {
  name: '',
  reasons: ['agent_offline', 'node_offline', 'always_on_stopped', 'disk_failing', 'pool_degraded', 'pool_errors'],
  siteIds: [],
  recipients: [],
  delayMinutes: 5,
  sendResolved: true,
  isEnabled: true,
}

interface RuleFormProps {
  rule: Rule | null
  locations: { id: string; name: string }[]
  onSaved: () => void
  onCancel: () => void
}

export function RuleForm({ rule, locations, onSaved, onCancel }: RuleFormProps) {
  const [fields, setFields] = useState<RuleSettings>(rule ?? NEW_RULE)
  const [recipients, setRecipients] = useState(() => (rule?.recipients ?? []).join(', '))
  const [error, setError] = useState<string | null>(null)
  const submit = async (event: FormEvent) => {
    event.preventDefault()
    if (fields.reasons.length === 0) return setError('Kies minstens één soort probleem')
    try {
      await saveRule({ ...fields, recipients: splitAddresses(recipients) }, rule?.id ?? null)
      onSaved()
    } catch (failure) {
      setError((failure as Error).message)
    }
  }
  return (
    <form className="form settings__form" onSubmit={submit}>
      <h3>{rule ? `${rule.name} wijzigen` : 'Nieuwe regel'}</h3>
      <RuleFields fields={fields} recipients={recipients} locations={locations} onRecipients={setRecipients} onChange={(changes) => setFields((current) => ({ ...current, ...changes }))} />
      {error && <p className="alert">{error}</p>}
      <div className="actions">
        <button type="submit" className="primary small">Opslaan</button>
        <button type="button" className="quiet small" onClick={onCancel}>Annuleren</button>
      </div>
    </form>
  )
}
