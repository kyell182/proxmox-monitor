import { useState } from 'react'
import { DecisionForm } from './DecisionForm'
import { ProposalDetails } from './ProposalDetails'
import type { Decision, Proposal } from './proposalsApi'
import { summarize } from './proposalTitle'

const STATES: Record<Proposal['state'], string> = {
  waiting: 'Wacht op jou',
  running: 'Bezig…',
  done: 'Uitgevoerd',
  failed: 'Mislukt',
  rejected: 'Afgewezen',
  expired: 'Verlopen',
  blocked: 'Afgekeurd door controle',
}

// What is over is one line until someone opens it.
const OPEN_AT_FIRST: Proposal['state'][] = ['waiting', 'running', 'failed']

interface Props {
  proposal: Proposal
  onDecide: (id: string, decision: Decision) => void
}

/** Everything that will happen, so that a person approves what they see. */
export function ProposalCard({ proposal, onDecide }: Props) {
  // Kept after deciding, so that the result of what was just approved stays in sight.
  const [isOpen, setIsOpen] = useState(() => OPEN_AT_FIRST.includes(proposal.state))
  const { title, rows } = summarize(proposal)
  const who = [proposal.location, `gevraagd door AI via ${proposal.askedBy}`, proposal.approvedBy && `goedgekeurd door ${proposal.approvedBy}`]
  return (
    <details className={`proposal proposal--${proposal.state}`} open={isOpen} onToggle={(event) => setIsOpen(event.currentTarget.open)}>
      <summary>
        <span className="proposal__title">{title}</span>
        <span className="proposal__state">{STATES[proposal.state]}</span>
      </summary>
      <div className="proposal__body">
        <ProposalDetails proposal={proposal} rows={rows} />
        {proposal.state === 'waiting' && (
          <DecisionForm proposal={proposal} onDecide={(decision) => onDecide(proposal.id, decision)} />
        )}
        <p className="proposal__who">{who.filter(Boolean).join(' · ')}</p>
      </div>
    </details>
  )
}
