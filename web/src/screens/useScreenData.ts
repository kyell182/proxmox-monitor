// Fetches what a screen shows.

import { useEffect, useState } from 'react'
import type { ScreenData } from './screen'
import { fetchScreen } from './screenApi'

const REFRESH_MILLISECONDS = 5000

/** Asks again and again. When that fails the last figures stay, with the reason. */
export function useScreenData(token: string) {
  const [data, setData] = useState<ScreenData | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let timer: ReturnType<typeof setTimeout>
    let isGone = false
    const ask = async () => {
      try {
        const fresh = await fetchScreen(token)
        if (isGone) return
        setData(fresh)
        setError(null)
      } catch (failure) {
        if (!isGone) setError((failure as Error).message)
      }
      if (!isGone) timer = setTimeout(ask, REFRESH_MILLISECONDS)
    }
    void ask()
    return () => {
      isGone = true
      clearTimeout(timer)
    }
  }, [token])

  return { data, error }
}
