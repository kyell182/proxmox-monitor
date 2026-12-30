// Making a token for a new agent.

import { useState, type FormEvent } from 'react'
import { createAgentToken, type IssuedToken } from './agentsApi'

export function NewAgentForm({ onIssued }: { onIssued: (issued: IssuedToken) => void }) {
  const [siteId, setSiteId] = useState('')
  const [error, setError] = useState<string | null>(null)
  const submit = async (event: FormEvent) => {
    event.preventDefault()
    try {
      onIssued(await createAgentToken(siteId))
      setSiteId('')
      setError(null)
    } catch (failure) {
      setError((failure as Error).message)
    }
  }
  return (
    <form className="form" onSubmit={submit}>
      <label>
        Locatie-id (kleine letters, cijfers, - en _)
        <input required pattern="[a-z0-9][a-z0-9_\-]*" maxLength={40} value={siteId} placeholder="kantoor" onChange={(event) => setSiteId(event.target.value)} />
      </label>
      {error && <p className="alert">{error}</p>}
      <div className="actions"><button type="submit" className="small">Token maken</button></div>
    </form>
  )
}
