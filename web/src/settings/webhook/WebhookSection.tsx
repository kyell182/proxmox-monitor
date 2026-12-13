import { useValue } from '../useValue'
import { readWebhook } from './webhookApi'
import { WebhookActions } from './WebhookActions'
import { WebhookForm } from './WebhookForm'

/** The address of a program such as n8n that is told what happens. */
export function WebhookSection() {
  const { value: webhook, error, reload } = useValue(readWebhook)
  return (
    <section className="card">
      <h2>Webhook (n8n)</h2>
      <p className="muted">Start een workflow in n8n of een ander programma. Welke problemen daar terechtkomen, kies je per meldregel. Het geheim gaat mee in de header <code>X-Monitor-Secret</code>.</p>
      {error && <p className="alert">{error}</p>}
      {webhook?.lastError && <p className="alert">Het laatste bericht is niet aangekomen. {webhook.lastError}</p>}
      {webhook !== undefined && <WebhookForm key={webhook?.url ?? 'new'} webhook={webhook} onSaved={() => void reload()} />}
      {webhook && <WebhookActions onChanged={() => void reload()} />}
    </section>
  )
}
