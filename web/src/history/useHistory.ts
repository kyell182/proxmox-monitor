// Fetches the history of a location and keeps it fresh.

import { useEffect, useState } from 'react'
import type { HistoryPoint, Timeframe } from './history'
import { useHistoryLoader } from './HistoryContext'

const REFRESH_MILLISECONDS = 60_000

export interface HistoryState {
  /** Null until the first answer; the old points stay when a refresh fails. */
  points: HistoryPoint[] | null
  hasFailed: boolean
}

const NOTHING: HistoryState = { points: null, hasFailed: false }

export function useHistory(siteId: string, timeframe: Timeframe): HistoryState {
  const load = useHistoryLoader()
  const [state, setState] = useState({ ...NOTHING, siteId })

  useEffect(() => {
    let isCancelled = false

    async function refresh() {
      try {
        const points = await load(siteId, timeframe)
        if (!isCancelled) setState({ siteId, points, hasFailed: false })
      } catch {
        if (!isCancelled) setState((previous) => ({ ...previous, hasFailed: true }))
      }
    }

    // Another period keeps the old points until the new ones are in; another site starts empty.
    setState((previous) => (previous.siteId === siteId ? { ...previous, hasFailed: false } : { ...NOTHING, siteId }))
    refresh()
    const timer = setInterval(refresh, REFRESH_MILLISECONDS)
    return () => {
      isCancelled = true
      clearInterval(timer)
    }
  }, [load, siteId, timeframe])

  return state.siteId === siteId ? state : NOTHING
}
