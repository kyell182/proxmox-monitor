// Approving or rejecting a proposal.

import { useState, type FormEvent } from 'react'
import { AccountChoice, type Choice } from './AccountChoice'
import type { Decision, Proposal } from '../proposalsApi'

interface Props {
  proposal: Proposal
  onDecide: (decision: Decision) => void
}

const EMPTY: Choice = { username: '', password: '', rootPassword: '', perMachine: false, names: '' }

function approval({ perMachine, names, ...login }: Choice, confirmName: string): Decision {
  if (!perMachine) return { kind: 'approve', ...login, confirmName }
  const usernames = names.split('\n').map((name) => name.trim()).filter(Boolean)
  return { kind: 'approve', username: '', password: '', rootPassword: '', confirmName, perMachine, usernames }
}

export function DecisionForm({ proposal: { names, needsPassword, allowsUsername, requiresUsername, confirmName }, onDecide }: Props) {
  const [choice, setChoice] = useState(EMPTY)
  const [typedName, setTypedName] = useState('')

  function approve(event: FormEvent) {
    event.preventDefault()
    onDecide(approval(choice, typedName))
  }

  return (
    <form className="proposal__decision" onSubmit={approve}>
      {needsPassword && (
        <AccountChoice choice={choice} machines={names.length} allowsUsername={allowsUsername} requiresUsername={requiresUsername} onChange={setChoice} />
      )}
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
