import { useEffect, useState } from 'react'
import type { HistoryPoint, Timeframe } from './history'
import { useHistoryLoader } from './HistoryContext'

const REFRESH_MILLISECONDS = 60_000

export interface HistoryState {
  /** Null until the first answer; the old points stay when a refresh fails. */
  points: HistoryPoint[] | null
  hasFailed: boolean
}

export function useHistory(siteId: string, timeframe: Timeframe): HistoryState {
  const load = useHistoryLoader()
  const [state, setState] = useState<HistoryState>({ points: null, hasFailed: false })

  useEffect(() => {
    let isCancelled = false

    async function refresh() {
      try {
        const points = await load(siteId, timeframe)
        if (!isCancelled) setState({ points, hasFailed: false })
      } catch {
        if (!isCancelled) setState((previous) => ({ points: previous.points, hasFailed: true }))
      }
    }

    setState({ points: null, hasFailed: false })
    refresh()
    const timer = setInterval(refresh, REFRESH_MILLISECONDS)
    return () => {
      isCancelled = true
      clearInterval(timer)
    }
  }, [load, siteId, timeframe])

  return state
}
