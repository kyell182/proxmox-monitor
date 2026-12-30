// The locations as the server pushes them.

import { useEffect, useState } from 'react'
import type { Site } from './site'
import type { SiteStreamOpener } from './siteStream'

export interface SitesState {
  /** Null until the first answer. After that the last known sites stay, also when the connection drops. */
  sites: Site[] | null
  error: string | null
}

export function useSites(openStream: SiteStreamOpener): SitesState {
  const [state, setState] = useState<SitesState>({ sites: null, error: null })

  useEffect(() => {
    return openStream({
      onSites: (sites) => setState({ sites, error: null }),
      onError: (error) => setState((previous) => ({ sites: previous.sites, error })),
    })
  }, [openStream])

  return state
}
