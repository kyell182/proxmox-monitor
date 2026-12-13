import { useState, type FormEvent } from 'react'
import { saveWebhook, type Webhook, type WebhookFields } from './webhookApi'

interface WebhookFormProps {
  webhook: Webhook | null
  onSaved: () => void
}

export function WebhookForm({ webhook, onSaved }: WebhookFormProps) {
  const [fields, setFields] = useState<WebhookFields>({ url: webhook?.url ?? '', secret: '', tellsProposals: webhook?.tellsProposals ?? true })
  const [message, setMessage] = useState<{ text: string; isError: boolean } | null>(null)
  const change = (changes: Partial<WebhookFields>) => {
    setFields((current) => ({ ...current, ...changes }))
    setMessage(null)
  }
  const submit = async (event: FormEvent) => {
    event.preventDefault()
    try {
      await saveWebhook(fields)
      change({ secret: '' })
      setMessage({ text: 'Opgeslagen', isError: false })
      onSaved()
    } catch (failure) {
      setMessage({ text: (failure as Error).message, isError: true })
    }
  }
  return (
    <form className="form" onSubmit={submit}>
      <label>Webhook-adres<input required type="url" value={fields.url} placeholder="https://n8n.voorbeeld.be/webhook/proxmox" onChange={(event) => change({ url: event.target.value })} /></label>
      <label>
        Geheim (minstens 16 tekens, hetzelfde als in n8n)
        <input type="password" autoComplete="new-password" minLength={16} value={fields.secret} placeholder={webhook ? 'Bewaard; leeg laten houdt het' : ''} onChange={(event) => change({ secret: event.target.value })} />
      </label>
      <label className="inline"><input type="checkbox" checked={fields.tellsProposals} onChange={(event) => change({ tellsProposals: event.target.checked })} />Ook melden als een voorstel van een AI op goedkeuring wacht</label>
      {message && <p className={message.isError ? 'alert' : 'settings__ok'}>{message.text}</p>}
      <div className="actions"><button type="submit" className="primary small">Webhook opslaan</button></div>
    </form>
  )
}
