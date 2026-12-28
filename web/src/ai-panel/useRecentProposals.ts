import { useState } from 'react'
import type { Proposal } from '../proposals/proposalsApi'

const isActive = (proposal: Proposal) => proposal.state === 'waiting' || proposal.state === 'running'

/** What still needs someone, and what did so while this page was open: the result stays in sight. */
export function useRecentProposals(proposals: Proposal[] | null): Proposal[] {
  const [seen, setSeen] = useState<ReadonlySet<string>>(new Set())
  const fresh = (proposals ?? []).filter((proposal) => isActive(proposal) && !seen.has(proposal.id))
  // Set while rendering, so that a new card never shows one frame late.
  if (fresh.length > 0) setSeen(new Set([...seen, ...fresh.map((proposal) => proposal.id)]))
  // Oldest first, as in a conversation.
  return (proposals ?? []).filter((proposal) => seen.has(proposal.id)).sort((a, b) => a.createdAt - b.createdAt)
}
