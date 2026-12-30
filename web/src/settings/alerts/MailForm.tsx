// The mail server.

import { useState, type FormEvent } from 'react'
import { AttemptMessage } from '../AttemptMessage'
import { useAttempt } from '../useAttempt'
import type { MailFields, MailServer, Security } from './alerts'
import { saveMail } from './alertsApi'

const PORTS: Record<Security, number> = { starttls: 587, tls: 465, none: 25 }
const EMPTY: MailFields = { host: '', port: PORTS.starttls, security: 'starttls', username: '', password: '', sender: '' }

function fieldsOf(server: MailServer | null): MailFields {
  if (!server) return EMPTY
  const { host, port, security, username, sender } = server
  return { host, port, security, username, sender, password: '' }
}

interface FieldsProps {
  fields: MailFields
  hasPassword: boolean
  onChange: (changes: Partial<MailFields>) => void
}

function ServerFields({ fields, onChange }: Omit<FieldsProps, 'hasPassword'>) {
  return (
    <div className="form-grid">
      <label>Mailserver<input required value={fields.host} placeholder="smtp.gmail.com" onChange={(event) => onChange({ host: event.target.value })} /></label>
      <label>
        Versleuteling
        <select value={fields.security} onChange={(event) => onChange({ security: event.target.value as Security, port: PORTS[event.target.value as Security] })}>
          <option value="starttls">STARTTLS</option>
          <option value="tls">TLS</option>
          <option value="none">Geen</option>
        </select>
      </label>
      <label>Poort<input required type="number" min={1} max={65535} value={fields.port} onChange={(event) => onChange({ port: Number(event.target.value) })} /></label>
    </div>
  )
}

function AccountFields({ fields, hasPassword, onChange }: FieldsProps) {
  return (
    <div className="form-grid">
      <label>Gebruikersnaam<input value={fields.username} autoComplete="off" onChange={(event) => onChange({ username: event.target.value })} /></label>
      <label>
        Wachtwoord
        <input type="password" autoComplete="new-password" value={fields.password} placeholder={hasPassword ? 'Bewaard; leeg laten houdt het' : ''} onChange={(event) => onChange({ password: event.target.value })} />
      </label>
      <label>Afzender<input required type="email" value={fields.sender} placeholder="monitor@voorbeeld.be" onChange={(event) => onChange({ sender: event.target.value })} /></label>
    </div>
  )
}

interface MailFormProps {
  server: MailServer | null
  onSaved: () => void
  /** Tells whether the fields differ from what is stored. */
  onUnsaved: (isUnsaved: boolean) => void
}

export function MailForm({ server, onSaved, onUnsaved }: MailFormProps) {
  const [fields, setFields] = useState(() => fieldsOf(server))
  const { message, clear, attempt } = useAttempt()
  const change = (changes: Partial<MailFields>) => {
    setFields((current) => ({ ...current, ...changes }))
    clear()
    onUnsaved(true)
  }
  const submit = (event: FormEvent) => {
    event.preventDefault()
    void attempt(async () => {
      await saveMail(fields)
      setFields((current) => ({ ...current, password: '' }))
      onUnsaved(false)
      onSaved()
    }, 'Opgeslagen')
  }
  return (
    <form className="form" onSubmit={submit}>
      <ServerFields fields={fields} onChange={change} />
      <AccountFields fields={fields} hasPassword={server?.hasPassword ?? false} onChange={change} />
      <AttemptMessage message={message} />
      <div className="actions"><button type="submit" className="primary small">Mailserver opslaan</button></div>
    </form>
  )
}
