// Fetches single lines, only when they are switched on.

import { useEffect, useState } from 'react'
import type { LinePoint, Timeframe } from '../history'
import { useLinesLoader } from '../HistoryContext'
import { fetchInGroups } from './fetchInGroups'

const REFRESH_MILLISECONDS = 60_000
/** An agent sends a line only after it was asked for, which takes a few seconds. */
const RETRY_MILLISECONDS = 3_000
const RETRIES = 8

interface Answer {
  site: string
  request: string
  lines: Record<string, LinePoint[]>
  hasFailed: boolean
  /** True while lines are missing and will be asked again shortly. */
  isWaiting: boolean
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
  // Sorted: the same lines in another order is not another question.
  const request = JSON.stringify([siteId, timeframe, [...subjects].sort()])
  const [answer, setAnswer] = useState<Answer>({ site: '', request: '', lines: {}, hasFailed: false, isWaiting: false })

  useEffect(() => {
    const [site, frame, asked] = JSON.parse(request) as [string, Timeframe, string[]]
    if (asked.length === 0) return
    let isCancelled = false
    let retries = RETRIES
    let retry: ReturnType<typeof setTimeout> | undefined

    async function refresh() {
      clearTimeout(retry)
      try {
        const lines = await fetchInGroups(asked, (group) => load(site, frame, group))
        if (isCancelled) return
        const isWaiting = retries > 0 && asked.some((id) => !lines[id])
        if (isWaiting) {
          retries -= 1
          retry = setTimeout(refresh, RETRY_MILLISECONDS)
        }
        setAnswer({ site, request, lines, hasFailed: false, isWaiting })
      } catch {
        // What was already there stays on screen.
        const kept = (previous: Answer) => (previous.site === site ? previous.lines : {})
        if (!isCancelled) setAnswer((previous) => ({ site, request, lines: kept(previous), hasFailed: true, isWaiting: false }))
      }
    }

    refresh()
    const timer = setInterval(refresh, REFRESH_MILLISECONDS)
    return () => {
      isCancelled = true
      clearInterval(timer)
      clearTimeout(retry)
    }
  }, [load, request])

  const isCurrent = answer.request === request
  return {
    // Until the new answer is in, the previous one stays, or the page would jump.
    lines: answer.site === siteId ? answer.lines : {},
    isLoading: subjects.length > 0 && (!isCurrent || answer.isWaiting),
    hasFailed: isCurrent && answer.hasFailed,
  }
}
