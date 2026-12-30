// Which proposals still show as a card in the conversation, and where.

import { useState } from 'react'
import type { Proposal } from '../proposals/proposalsApi'

const isActive = (proposal: Proposal) => proposal.state === 'waiting' || proposal.state === 'running'
// What a person turned down, or let pass, has nothing left to show; it stays in the history.
const isDropped = (proposal: Proposal) => proposal.state === 'rejected' || proposal.state === 'expired'

export interface Placed {
  proposal: Proposal
  /** After how many messages of the conversation the card stands. */
  after: number
}

/**
 * The cards of the conversation: what still needs someone, and what did so while this page was open. Each keeps
 * the place where it came in, so that later questions and answers come below it.
 */
export function useRecentProposals(proposals: Proposal[] | null, messageCount: number): Placed[] {
  const [seen, setSeen] = useState<ReadonlyMap<string, number>>(new Map())
  const [counted, setCounted] = useState(messageCount)
  // Set while rendering, so that a new card never shows one frame late.
  if (counted !== messageCount) {
    setCounted(messageCount)
    // A new conversation: only what still needs someone comes along, at the top.
    if (messageCount === 0) setSeen(new Map((proposals ?? []).filter((one) => isActive(one) && seen.has(one.id)).map((one) => [one.id, 0])))
  }
  const fresh = (proposals ?? []).filter((proposal) => isActive(proposal) && !seen.has(proposal.id))
  // A question and its answer stay together, so a card never comes between them.
  if (fresh.length > 0) setSeen(new Map([...seen, ...fresh.map((one) => [one.id, messageCount + (messageCount % 2)] as const)]))

  return (proposals ?? [])
    .filter((proposal) => seen.has(proposal.id) && !isDropped(proposal))
    // Oldest first, as in a conversation.
    .sort((a, b) => a.createdAt - b.createdAt)
    .map((proposal) => ({ proposal, after: seen.get(proposal.id) ?? 0 }))
}
