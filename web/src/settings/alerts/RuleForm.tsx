import { useState, type FormEvent } from 'react'
import { readPush } from '../push/pushApi'
import type { Location } from '../screens/screensApi'
import { useValue } from '../useValue'
import { splitList, type Rule, type RuleSettings } from './alerts'
import { saveRule } from './alertsApi'
import { RuleFields } from './RuleFields'
import { SERIOUS } from './ruleTemplates'
import { TemplatePicker } from './TemplatePicker'

const NEW_RULE: RuleSettings = {
  name: '',
  reasons: SERIOUS.rule.reasons,
  siteIds: [],
  tags: [],
  recipients: [],
  delayMinutes: 5,
  sendResolved: true,
  useWebhook: false,
  usePush: false,
  isEnabled: true,
}

interface RuleFormProps {
  rule: Rule | null
  locations: Location[]
  onSaved: () => void
  onCancel: () => void
}

export function RuleForm({ rule, locations, onSaved, onCancel }: RuleFormProps) {
  const { value: push } = useValue(readPush)
  const [fields, setFields] = useState<RuleSettings>(rule ?? NEW_RULE)
  const [recipients, setRecipients] = useState(() => (rule?.recipients ?? []).join(', '))
  const [tags, setTags] = useState(() => (rule?.tags ?? []).join(', '))
  const [error, setError] = useState<string | null>(null)
  const submit = async (event: FormEvent) => {
    event.preventDefault()
    if (fields.reasons.length === 0) return setError('Kies minstens één soort probleem')
    try {
      await saveRule({ ...fields, tags: splitList(tags), recipients: splitList(recipients) }, rule?.id ?? null)
      onSaved()
    } catch (failure) {
      setError((failure as Error).message)
    }
  }
  return (
    <form className="form settings__form" onSubmit={submit}>
      <h3>{rule ? `${rule.name} wijzigen` : 'Nieuwe regel'}</h3>
      {!rule && <TemplatePicker name={fields.name} onPick={(picked) => setFields((current) => ({ ...current, ...picked }))} />}
      <RuleFields
        fields={fields}
        typed={{ tags, recipients }}
        locations={locations}
        hasPush={push?.isEnabled ?? false}
        onTyped={{ tags: setTags, recipients: setRecipients }}
        onChange={(changes) => setFields((current) => ({ ...current, ...changes }))}
      />
      {error && <p className="alert">{error}</p>}
      <div className="actions">
        <button type="submit" className="primary small">Opslaan</button>
        <button type="button" className="quiet small" onClick={onCancel}>Annuleren</button>
      </div>
    </form>
  )
}
