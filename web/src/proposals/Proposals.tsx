import { useState } from 'react'
import { ProposalCard } from './ProposalCard'
import './proposals.css'
import { useProposals } from './useProposals'

/** The button in the header with what waits for a decision. Shows nothing when AI actions are off. */
export function Proposals() {
  const [isOpen, setIsOpen] = useState(false)
  const { proposals, error, decide } = useProposals()
  if (!proposals) return null
  const waiting = proposals.filter((proposal) => proposal.state === 'waiting').length

  return (
    <>
      <button className={waiting ? 'small outline-accent' : 'small'} aria-expanded={isOpen} onClick={() => setIsOpen(!isOpen)}>
        Voorstellen{waiting > 0 && ` (${waiting})`}
      </button>
      {isOpen && (
        <aside className="proposals card" aria-label="Voorstellen">
          <header className="proposals__header">
            <h2>Voorstellen</h2>
            <button className="small quiet" onClick={() => setIsOpen(false)}>Sluiten</button>
          </header>
          {error && <p className="proposal__warning">{error}</p>}
          {proposals.length === 0 && <p className="muted">Nog geen voorstellen. Vraag de AI om iets klaar te zetten.</p>}
          {proposals.map((proposal) => <ProposalCard key={proposal.id} proposal={proposal} onDecide={decide} />)}
        </aside>
      )}
    </>
  )
}
