import { useCallback, useEffect, useState } from 'react'
import { fetchProposals, sendDecision, type Account, type Decision, type Proposal } from './proposalsApi'

// A proposal can arrive at any moment, from an AI working elsewhere.
const REFRESH_MILLISECONDS = 5000

export function useProposals() {
  const [proposals, setProposals] = useState<Proposal[] | null>(null)
  const [error, setError] = useState('')
  // Only here, in the memory of this page: the server does not keep the passwords.
  const [accounts, setAccounts] = useState<Record<string, Account[]>>({})

  const refresh = useCallback(() => fetchProposals().then(setProposals).catch(() => {}), [])

  useEffect(() => {
    refresh()
    const timer = setInterval(refresh, REFRESH_MILLISECONDS)
    return () => clearInterval(timer)
  }, [refresh])

  async function decide(id: string, decision: Decision) {
    setError('')
    try {
      const made = await sendDecision(id, decision)
      if (made.length > 0) setAccounts((known) => ({ ...known, [id]: made }))
    } catch (failure) {
      setError(failure instanceof Error ? failure.message : 'Onbekende fout')
    }
    await refresh()
  }

  return { proposals, error, accounts, decide }
}

/** The state once it is known that AI actions are on. */
export type ProposalsState = ReturnType<typeof useProposals> & { proposals: Proposal[] }
