// Sends a test e-mail.

import { useState, type FormEvent } from 'react'
import { AttemptMessage } from '../AttemptMessage'
import { useAttempt } from '../useAttempt'
import { sendTestMail } from './alertsApi'

export function TestMail({ isUnsaved }: { isUnsaved: boolean }) {
  const [recipient, setRecipient] = useState('')
  const [isBusy, setIsBusy] = useState(false)
  const { message, attempt } = useAttempt()
  const submit = async (event: FormEvent) => {
    event.preventDefault()
    setIsBusy(true)
    await attempt(() => sendTestMail(recipient), 'Verstuurd. Kijk ook bij de ongewenste mail.')
    setIsBusy(false)
  }
  return (
    <form className="form settings__form" onSubmit={submit}>
      <label>Testmail sturen naar<input required type="email" value={recipient} onChange={(event) => setRecipient(event.target.value)} /></label>
      <AttemptMessage message={message} />
      {isUnsaved && <p className="muted">Sla eerst de mailserver op: de testmail gebruikt wat opgeslagen is.</p>}
      <div className="actions"><button type="submit" className="small" disabled={isBusy || isUnsaved}>{isBusy ? 'Versturen…' : 'Testmail'}</button></div>
    </form>
  )
}
