import { useState, type FormEvent } from 'react'
import type { Decision } from './proposalsApi'

// The server enforces this too.
const MIN_PASSWORD_LENGTH = 8

interface Props {
  needsPassword: boolean
  onDecide: (decision: Decision) => void
}

export function DecisionForm({ needsPassword, onDecide }: Props) {
  const [password, setPassword] = useState('')

  function approve(event: FormEvent) {
    event.preventDefault()
    onDecide({ kind: 'approve', password })
  }

  return (
    <form className="proposal__decision" onSubmit={approve}>
      {needsPassword && (
        <label>
          Wachtwoord voor root in de nieuwe machines
          <input type="password" autoComplete="new-password" required minLength={MIN_PASSWORD_LENGTH}
            value={password} onChange={(event) => setPassword(event.target.value)} />
        </label>
      )}
      <div className="actions">
        <button type="submit" className="primary">Goedkeuren en aanmaken</button>
        <button type="button" className="danger" onClick={() => onDecide({ kind: 'reject' })}>Afwijzen</button>
      </div>
    </form>
  )
}
