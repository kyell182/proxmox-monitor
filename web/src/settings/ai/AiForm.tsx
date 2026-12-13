import { useState, type FormEvent } from 'react'
import { saveAi, testAi, type AiFields, type AiModel } from './aiApi'

interface AiFormProps {
  model: AiModel | null
  onSaved: () => void
}

interface Message {
  text: string
  isError: boolean
}

export function AiForm({ model, onSaved }: AiFormProps) {
  const [fields, setFields] = useState<AiFields>({ url: model?.url ?? '', model: model?.model ?? '', key: '' })
  const [message, setMessage] = useState<Message | null>(null)
  const change = (changes: Partial<AiFields>) => {
    setFields((current) => ({ ...current, ...changes }))
    setMessage(null)
  }
  const attempt = async (action: () => Promise<unknown>, done: string) => {
    setMessage({ text: 'Bezig…', isError: false })
    try {
      await action()
      setMessage({ text: done, isError: false })
    } catch (failure) {
      setMessage({ text: (failure as Error).message, isError: true })
    }
  }
  const save = (event: FormEvent) => {
    event.preventDefault()
    void attempt(async () => {
      await saveAi(fields)
      setFields((current) => ({ ...current, key: '' }))
      onSaved()
    }, 'Opgeslagen. Herlaad de pagina om de knop voor de assistent te zien.')
  }
  return (
    <form className="form" onSubmit={save}>
      <label>URL van de AI-server<input required type="url" value={fields.url} placeholder="https://ai.voorbeeld.be/v1" onChange={(event) => change({ url: event.target.value })} /></label>
      <label>Model<input required value={fields.model} onChange={(event) => change({ model: event.target.value })} /></label>
      <label>
        Sleutel (leeg als de server er geen vraagt)
        <input type="password" autoComplete="new-password" value={fields.key} placeholder={model?.hasKey ? 'Bewaard; leeg laten houdt hem' : ''} onChange={(event) => change({ key: event.target.value })} />
      </label>
      {message && <p className={message.isError ? 'alert' : 'settings__ok'} role="status">{message.text}</p>}
      <div className="actions">
        <button type="button" className="small" disabled={!fields.url || !fields.model} onClick={() => void attempt(() => testAi(fields), 'Het model antwoordt')}>Testen</button>
        <button type="submit" className="primary small">Model opslaan</button>
      </div>
    </form>
  )
}
