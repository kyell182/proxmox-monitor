import { useState, type FormEvent } from 'react'
import { sendTestMail } from './alertsApi'

export function TestMail({ isUnsaved }: { isUnsaved: boolean }) {
  const [recipient, setRecipient] = useState('')
  const [isBusy, setIsBusy] = useState(false)
  const [message, setMessage] = useState<{ text: string; isError: boolean } | null>(null)
  const submit = async (event: FormEvent) => {
    event.preventDefault()
    setIsBusy(true)
    setMessage(null)
    try {
      await sendTestMail(recipient)
      setMessage({ text: 'Verstuurd. Kijk ook bij de ongewenste mail.', isError: false })
    } catch (failure) {
      setMessage({ text: (failure as Error).message, isError: true })
    }
    setIsBusy(false)
  }
  return (
    <form className="form settings__form" onSubmit={submit}>
      <label>Testmail sturen naar<input required type="email" value={recipient} onChange={(event) => setRecipient(event.target.value)} /></label>
      {message && <p className={message.isError ? 'alert' : 'settings__ok'}>{message.text}</p>}
      {isUnsaved && <p className="muted">Sla eerst de mailserver op: de testmail gebruikt wat opgeslagen is.</p>}
      <div className="actions"><button type="submit" className="small" disabled={isBusy || isUnsaved}>{isBusy ? 'Versturen…' : 'Testmail'}</button></div>
    </form>
  )
}
