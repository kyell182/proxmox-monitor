import { useEffect, useState } from 'react'
import type { Site } from './site'

const REFRESH_MILLISECONDS = 5_000

export type SitesLoader = () => Promise<Site[]>

export interface SitesState {
  /** Null until the first answer. After that the last known sites stay, also when a refresh fails. */
  sites: Site[] | null
  error: string | null
}

export function useSites(load: SitesLoader): SitesState {
  const [state, setState] = useState<SitesState>({ sites: null, error: null })

  useEffect(() => {
    let isCancelled = false

    async function refresh() {
      try {
        const sites = await load()
        if (!isCancelled) setState({ sites, error: null })
      } catch (error) {
        const message = error instanceof Error ? error.message : 'Onbekende fout'
        if (!isCancelled) setState((previous) => ({ sites: previous.sites, error: message }))
      }
    }

    refresh()
    const timer = setInterval(refresh, REFRESH_MILLISECONDS)
    return () => {
      isCancelled = true
      clearInterval(timer)
    }
  }, [load])

  return state
}
