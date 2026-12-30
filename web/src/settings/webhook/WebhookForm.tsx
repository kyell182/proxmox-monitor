// The webhook.

import { useState, type FormEvent } from 'react'
import { AttemptMessage } from '../AttemptMessage'
import { useAttempt } from '../useAttempt'
import { saveWebhook, type Webhook, type WebhookFields } from './webhookApi'

interface WebhookFormProps {
  webhook: Webhook | null
  onSaved: () => void
}

export function WebhookForm({ webhook, onSaved }: WebhookFormProps) {
  const [fields, setFields] = useState<WebhookFields>({ url: webhook?.url ?? '', secret: '', tellsProposals: webhook?.tellsProposals ?? true })
  const { message, clear, attempt } = useAttempt()
  const change = (changes: Partial<WebhookFields>) => {
    setFields((current) => ({ ...current, ...changes }))
    clear()
  }
  const submit = (event: FormEvent) => {
    event.preventDefault()
    void attempt(async () => {
      await saveWebhook(fields)
      change({ secret: '' })
      onSaved()
    }, 'Opgeslagen')
  }
  return (
    <form className="form" onSubmit={submit}>
      <label>Webhook-adres<input required type="url" value={fields.url} placeholder="https://n8n.voorbeeld.be/webhook/proxmox" onChange={(event) => change({ url: event.target.value })} /></label>
      <label>
        Geheim (minstens 16 tekens, hetzelfde als in n8n)
        <input type="password" autoComplete="new-password" minLength={16} value={fields.secret} placeholder={webhook ? 'Bewaard; leeg laten houdt het' : ''} onChange={(event) => change({ secret: event.target.value })} />
      </label>
      <label className="inline"><input type="checkbox" checked={fields.tellsProposals} onChange={(event) => change({ tellsProposals: event.target.checked })} />Ook melden als een voorstel van een AI op goedkeuring wacht</label>
      <AttemptMessage message={message} />
      <div className="actions"><button type="submit" className="primary small">Webhook opslaan</button></div>
    </form>
  )
}
