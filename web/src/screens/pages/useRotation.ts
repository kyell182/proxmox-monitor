import { useEffect, useState } from 'react'

/** How many turns have passed; 0 seconds stands still. */
export function useTurn(seconds: number): number {
  const [turn, setTurn] = useState(0)

  useEffect(() => {
    if (seconds === 0) return
    const timer = setInterval(() => setTurn((current) => current + 1), seconds * 1000)
    return () => clearInterval(timer)
  }, [seconds])

  return turn
}

/** Which page is on screen now, when the screen shows one at a time. */
export function useRotation(pages: number, seconds: number): number {
  const turn = useTurn(seconds)
  return pages > 0 ? turn % pages : 0
}
