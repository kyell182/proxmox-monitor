import { DecisionForm } from './DecisionForm'
import type { Decision, Proposal } from './proposalsApi'
import { ScriptText } from './ScriptText'

const STATES: Record<Proposal['state'], string> = {
  waiting: 'Wacht op jou',
  running: 'Bezig…',
  done: 'Uitgevoerd',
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
  const where = proposal.location ? [['Locatie', proposal.location]] : []
  const changes = [...where, ...proposal.changes, ['Gevraagd door', `AI via ${proposal.askedBy}`]]
  return (
    <article className={`proposal proposal--${proposal.state}`}>
      <strong>{STATES[proposal.state]}</strong>
      <dl>
        {changes.map(([label, value]) => (
          <div key={label}><dt>{label}</dt><dd>{value}</dd></div>
        ))}
      </dl>
      {proposal.script && <ScriptText title="Script: lees dit voor je goedkeurt" text={proposal.script} />}
      {proposal.warnings.map((warning) => <p key={warning} className="proposal__warning">{warning}</p>)}
      {proposal.results.map((result) => (
        <div key={result.name}>
          <p>{result.ok ? '✓' : '✗'} {result.name} {result.vmid} {result.message}</p>
          {result.output && <ScriptText title={`Uitvoer van ${result.name}`} text={result.output} />}
        </div>
      ))}
      {proposal.approvedBy && <p className="muted">Goedgekeurd door {proposal.approvedBy}</p>}
      {proposal.state === 'waiting' && (
        <DecisionForm proposal={proposal} onDecide={(decision) => onDecide(proposal.id, decision)} />
      )}
    </article>
  )
}
