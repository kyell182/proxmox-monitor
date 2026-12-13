import { useState } from 'react'
import { ConfirmButton } from '../ConfirmButton'
import { deleteWebhook, testWebhook } from './webhookApi'

/** Trying out or removing what is stored. */
export function WebhookActions({ onChanged }: { onChanged: () => void }) {
  const [message, setMessage] = useState<{ text: string; isError: boolean } | null>(null)
  const test = async () => {
    setMessage(null)
    try {
      await testWebhook()
      setMessage({ text: 'Proefbericht aangekomen.', isError: false })
    } catch (failure) {
      setMessage({ text: (failure as Error).message, isError: true })
    }
    onChanged()
  }
  return (
    <div className="form settings__form">
      {message && <p className={message.isError ? 'alert' : 'settings__ok'}>{message.text}</p>}
      <div className="actions">
        <button type="button" className="small" onClick={() => void test()}>Proefbericht</button>
        <ConfirmButton label="Verwijderen" question="Webhook verwijderen?" onConfirm={() => void deleteWebhook().then(onChanged)} />
      </div>
    </div>
  )
}
