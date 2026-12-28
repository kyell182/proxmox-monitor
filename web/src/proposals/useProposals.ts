import { useCallback, useEffect, useState } from 'react'
import { fetchProposals, sendDecision, type Account, type Decision, type Proposal } from './proposalsApi'

// A proposal can arrive at any moment, from an AI working elsewhere.
const REFRESH_MILLISECONDS = 5000
// Faster while something is being carried out, so that the steps can be followed.
const RUNNING_MILLISECONDS = 2000

export function useProposals() {
  const [proposals, setProposals] = useState<Proposal[] | null>(null)
  const [error, setError] = useState('')
  // Only here, in the memory of this page: the server does not keep the passwords.
  const [accounts, setAccounts] = useState<Record<string, Account[]>>({})

  const refresh = useCallback(() => fetchProposals().then(setProposals).catch(() => {}), [])

  const isRunning = proposals?.some((proposal) => proposal.state === 'running') ?? false

  useEffect(() => {
    refresh()
    const timer = setInterval(refresh, isRunning ? RUNNING_MILLISECONDS : REFRESH_MILLISECONDS)
    return () => clearInterval(timer)
  }, [refresh, isRunning])

  // The same function every time, so that the cards are not drawn again for every word of an answer.
  const decide = useCallback(async (id: string, decision: Decision) => {
    setError('')
    try {
      const made = await sendDecision(id, decision)
      if (made.length > 0) setAccounts((known) => ({ ...known, [id]: made }))
    } catch (failure) {
      setError(failure instanceof Error ? failure.message : 'Onbekende fout')
    }
    await refresh()
  }, [refresh])

  return { proposals, error, accounts, decide, refresh }
}

/** The state once it is known that AI actions are on. */
export type ProposalsState = ReturnType<typeof useProposals> & { proposals: Proposal[] }
