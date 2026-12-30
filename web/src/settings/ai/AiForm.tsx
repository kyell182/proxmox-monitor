// Choosing the model of the assistant.

import { useState, type FormEvent } from 'react'
import { AttemptMessage } from '../AttemptMessage'
import { useAttempt } from '../useAttempt'
import { saveAi, testAi, type AiFields, type AiModel } from './aiApi'

interface AiFormProps {
  model: AiModel | null
  onSaved: () => void
}

export function AiForm({ model, onSaved }: AiFormProps) {
  const [fields, setFields] = useState<AiFields>({ url: model?.url ?? '', model: model?.model ?? '', key: '' })
  const { message, clear, attempt } = useAttempt()
  const change = (changes: Partial<AiFields>) => {
    setFields((current) => ({ ...current, ...changes }))
    clear()
  }
  const save = (event: FormEvent) => {
    event.preventDefault()
    void attempt(async () => {
      await saveAi(fields)
      setFields((current) => ({ ...current, key: '' }))
      onSaved()
    }, 'Opgeslagen. Herlaad de pagina om de knop voor de assistent te zien.', 'Bezig…')
  }
  return (
    <form className="form" onSubmit={save}>
      <label>URL van de AI-server<input required type="url" value={fields.url} placeholder="https://ai.voorbeeld.be/v1" onChange={(event) => change({ url: event.target.value })} /></label>
      <label>Model<input required value={fields.model} onChange={(event) => change({ model: event.target.value })} /></label>
      <label>
        Sleutel (leeg als de server er geen vraagt)
        <input type="password" autoComplete="new-password" value={fields.key} placeholder={model?.hasKey ? 'Bewaard; leeg laten houdt hem' : ''} onChange={(event) => change({ key: event.target.value })} />
      </label>
      <AttemptMessage message={message} />
      <div className="actions">
        <button type="button" className="small" disabled={!fields.url || !fields.model} onClick={() => void attempt(() => testAi(fields), 'Het model antwoordt', 'Bezig…')}>Testen</button>
        {(!fields.url || !fields.model) && <small className="muted">Testen kan zodra de URL en het model ingevuld zijn.</small>}
        <button type="submit" className="primary small">Model opslaan</button>
      </div>
    </form>
  )
}
