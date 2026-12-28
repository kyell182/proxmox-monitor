import { useState, type FormEvent } from 'react'
import { LoginFields } from './LoginFields'
import type { Decision, Proposal } from './proposalsApi'

interface Props {
  proposal: Proposal
  onDecide: (decision: Decision) => void
}

export function DecisionForm({ proposal: { needsPassword, allowsUsername, requiresUsername, confirmName }, onDecide }: Props) {
  const [login, setLogin] = useState({ username: '', password: '', rootPassword: '' })
  const [typedName, setTypedName] = useState('')

  function approve(event: FormEvent) {
    event.preventDefault()
    onDecide({ kind: 'approve', ...login, confirmName: typedName })
  }

  return (
    <form className="proposal__decision" onSubmit={approve}>
      {needsPassword && <LoginFields login={login} allowsUsername={allowsUsername} requiresUsername={requiresUsername} onChange={setLogin} />}
      {confirmName && (
        <label>
          Typ {confirmName} om te bevestigen
          <input required autoComplete="off" value={typedName} onChange={(event) => setTypedName(event.target.value)} />
        </label>
      )}
      <div className="actions">
        <button type="submit" className="primary" disabled={confirmName !== null && typedName.trim() !== confirmName}>
          Goedkeuren en uitvoeren
        </button>
        <button type="button" className="quiet" onClick={() => onDecide({ kind: 'reject' })}>Afwijzen</button>
      </div>
    </form>
  )
}
