import { useState } from 'react'
import { useValue } from '../useValue'
import { readMail } from './alertsApi'
import { MailForm } from './MailForm'
import { TestMail } from './TestMail'

/** The mailbox the alerts are sent from. */
export function MailSection() {
  const { value: server, error, reload } = useValue(readMail)
  const [isUnsaved, setIsUnsaved] = useState(false)
  return (
    <section className="card">
      <h2>E-mail</h2>
      <p className="muted">De mailbox waarmee de meldingen verstuurd worden. Bij Gmail gebruik je een app-wachtwoord, niet je gewone wachtwoord.</p>
      {error && <p className="alert">{error}</p>}
      {server?.lastError && <p className="alert">De laatste mail is niet verstuurd. {server.lastError}</p>}
      {server !== undefined && <MailForm server={server} onSaved={() => void reload()} onUnsaved={setIsUnsaved} />}
      {server && <TestMail isUnsaved={isUnsaved} />}
    </section>
  )
}
