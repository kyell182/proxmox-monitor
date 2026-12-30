// Waits until somebody typed the code of this tv.

import { useEffect, useState } from 'react'
import { askPairing, openPairing, type PairingCode } from './pairingApi'

const ASK_MILLISECONDS = 3000

/** Shows a code, asks whether somebody typed it, and gets a new one when it expired. */
export function usePairing(onPaired: (token: string) => void) {
  const [code, setCode] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let timer: ReturnType<typeof setTimeout>
    let isGone = false
    let waiting: PairingCode | null = null
    const step = async () => {
      try {
        if (!waiting) {
          waiting = await openPairing()
          if (!isGone) setCode(waiting.code)
        } else {
          const answer = await askPairing(waiting.secret)
          if (answer === 'expired') waiting = null
          else if (answer && !isGone) return onPaired(answer)
        }
        if (!isGone) setError(null)
      } catch (failure) {
        if (!isGone) setError((failure as Error).message)
      }
      if (!isGone) timer = setTimeout(step, ASK_MILLISECONDS)
    }
    void step()
    return () => {
      isGone = true
      clearTimeout(timer)
    }
  }, [onPaired])

  return { code, error }
}
