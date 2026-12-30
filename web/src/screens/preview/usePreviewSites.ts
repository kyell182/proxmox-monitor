// The sites for the preview.

import { useEffect, useState } from 'react'
import { request } from '../../settings/request'
import type { Site } from '../../sites/site'

const REFRESH_MILLISECONDS = 5000

/** The preview belongs to a logged-in admin, so it reads the sites as the page does, without a screen key. */
export function usePreviewSites() {
  const [sites, setSites] = useState<Site[] | null>(null)
  const [error, setError] = useState<string | null>(null)
  useEffect(() => {
    const read = () =>
      request<Site[]>('/api/sites').then(
        (fresh) => { setSites(fresh); setError(null) },
        (failure: Error) => setError(failure.message),
      )
    void read()
    const timer = setInterval(read, REFRESH_MILLISECONDS)
    return () => clearInterval(timer)
  }, [])
  return { sites, error }
}
