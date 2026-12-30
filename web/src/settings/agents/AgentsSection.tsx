// The agents: which report, and withdrawing them.

import { useState } from 'react'
import { formatAge } from '../../shared/formatFigures'
import { ConfirmButton } from '../ConfirmButton'
import { useLoaded } from '../useLoaded'
import { IssuedTokenNotice } from './IssuedTokenNotice'
import { NewAgentForm } from './NewAgentForm'
import { listAgents, revokeAgentToken, type Agent, type IssuedToken } from './agentsApi'

function AgentRow({ agent, onRevoke }: { agent: Agent; onRevoke: () => void }) {
  const seen = agent.secondsSinceReport === null ? 'nog niets gemeld' : `laatste melding ${formatAge(agent.secondsSinceReport)}`
  return (
    <li className="list-row">
      <strong>{agent.siteId}</strong>
      <span className="muted">{seen}</span>
      {agent.canAct && <span className="chip chip--accent">voert voorstellen uit</span>}
      <span className="settings__row-end"><ConfirmButton label="Intrekken" question="Token intrekken?" onConfirm={onRevoke} /></span>
    </li>
  )
}

/** The tokens of the agents in networks the monitor cannot reach itself. */
export function AgentsSection() {
  const { items, error, reload } = useLoaded(listAgents)
  const [issued, setIssued] = useState<IssuedToken | null>(null)
  const show = (token: IssuedToken) => {
    setIssued(token)
    void reload()
  }
  return (
    <section className="card">
      <h2>Agents</h2>
      <p className="muted">Voor netwerken waar de monitor niet bij kan: elke locatie krijgt een eigen token. De teller voor "wie met wie praat" gebruikt er ook een, met de locatie-id van de verbinding.</p>
      {error && <p className="alert">{error}</p>}
      <ul>
        {items?.map((agent) => <AgentRow key={agent.siteId} agent={agent} onRevoke={() => void revokeAgentToken(agent.siteId).then(reload)} />)}
      </ul>
      {issued && <IssuedTokenNotice issued={issued} onDone={() => setIssued(null)} />}
      <NewAgentForm onIssued={show} />
    </section>
  )
}
