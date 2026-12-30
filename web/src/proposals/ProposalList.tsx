// All proposals as cards.

import { ProposalCard } from './card/ProposalCard'
import './proposals.css'
import type { ProposalsState } from './useProposals'

export function ProposalList({ proposals, error, accounts, decide }: Omit<ProposalsState, 'refresh'>) {
  return (
    <div className="proposals">
      {error && <p className="proposal__warning">{error}</p>}
      {proposals.length === 0 && <p className="muted">Nog geen voorstellen. Wat je bij Nieuw of aan de assistent vraagt, komt hier eerst als kaart; er verandert niets tot een beheerder goedkeurt.</p>}
      {proposals.map((proposal) => <ProposalCard key={proposal.id} proposal={proposal} accounts={accounts[proposal.id]} onDecide={decide} />)}
    </div>
  )
}
