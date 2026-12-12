import { DecisionForm } from './DecisionForm'
import type { Decision, Proposal } from './proposalsApi'

const STATES: Record<Proposal['state'], string> = {
  waiting: 'Wacht op jou',
  running: 'Bezig…',
  done: 'Aangemaakt',
  failed: 'Mislukt',
  rejected: 'Afgewezen',
  expired: 'Verlopen',
}

interface Props {
  proposal: Proposal
  onDecide: (id: string, decision: Decision) => void
}

/** Everything that will happen, so that a person approves what they see. */
export function ProposalCard({ proposal, onDecide }: Props) {
  const changes = [...proposal.changes, ['Gevraagd door', `AI via ${proposal.askedBy}`]]
  return (
    <article className={`proposal proposal--${proposal.state}`}>
      <strong>{STATES[proposal.state]}</strong>
      <dl>
        {changes.map(([label, value]) => (
          <div key={label}><dt>{label}</dt><dd>{value}</dd></div>
        ))}
      </dl>
      {proposal.warnings.map((warning) => <p key={warning} className="proposal__warning">{warning}</p>)}
      {proposal.results.map((result) => (
        <p key={result.name}>{result.ok ? '✓' : '✗'} {result.name} {result.vmid} {result.message}</p>
      ))}
      {proposal.approvedBy && <p className="muted">Goedgekeurd door {proposal.approvedBy}</p>}
      {proposal.state === 'waiting' && (
        <DecisionForm needsPassword={proposal.needsPassword} onDecide={(decision) => onDecide(proposal.id, decision)} />
      )}
    </article>
  )
}
