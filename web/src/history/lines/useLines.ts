import { useEffect, useState } from 'react'
import type { LinePoint, Timeframe } from '../history'
import { useLinesLoader } from '../HistoryContext'
import { fetchInGroups } from './fetchInGroups'

const REFRESH_MILLISECONDS = 60_000

interface Answer {
  request: string
  lines: Record<string, LinePoint[]>
  hasFailed: boolean
}

export interface LinesState {
  lines: Record<string, LinePoint[]>
  /** True while the answer for this choice is not in yet. */
  isLoading: boolean
  hasFailed: boolean
}

/** The history of the chosen servers, guests and storages; nothing is asked when none is chosen. */
export function useLines(siteId: string, timeframe: Timeframe, subjects: string[]): LinesState {
  const load = useLinesLoader()
  const request = JSON.stringify([siteId, timeframe, subjects])
  const [answer, setAnswer] = useState<Answer>({ request: '', lines: {}, hasFailed: false })

  useEffect(() => {
    const [site, frame, asked] = JSON.parse(request) as [string, Timeframe, string[]]
    if (asked.length === 0) return
    let isCancelled = false

    async function refresh() {
      try {
        const lines = await fetchInGroups(asked, (group) => load(site, frame, group))
        if (!isCancelled) setAnswer({ request, lines, hasFailed: false })
      } catch {
        if (!isCancelled) setAnswer({ request, lines: {}, hasFailed: true })
      }
    }

    refresh()
    const timer = setInterval(refresh, REFRESH_MILLISECONDS)
    return () => {
      isCancelled = true
      clearInterval(timer)
    }
  }, [load, request])

  const isCurrent = answer.request === request
  return {
    lines: isCurrent ? answer.lines : {},
    isLoading: subjects.length > 0 && !isCurrent,
    hasFailed: isCurrent && answer.hasFailed,
  }
}
