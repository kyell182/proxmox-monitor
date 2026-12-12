import { useCallback, useEffect, useState } from 'react'
import { fetchProposals, sendDecision, type Decision, type Proposal } from './proposalsApi'

// A proposal can arrive at any moment, from an AI working elsewhere.
const REFRESH_MILLISECONDS = 5000

export function useProposals() {
  const [proposals, setProposals] = useState<Proposal[] | null>(null)
  const [error, setError] = useState('')

  const refresh = useCallback(() => fetchProposals().then(setProposals).catch(() => {}), [])

  useEffect(() => {
    refresh()
    const timer = setInterval(refresh, REFRESH_MILLISECONDS)
    return () => clearInterval(timer)
  }, [refresh])

  async function decide(id: string, decision: Decision) {
    setError('')
    try {
      await sendDecision(id, decision)
    } catch (failure) {
      setError(failure instanceof Error ? failure.message : 'Onbekende fout')
    }
    await refresh()
  }

  return { proposals, error, decide }
}

/** The state once it is known that AI actions are on. */
export type ProposalsState = ReturnType<typeof useProposals> & { proposals: Proposal[] }
