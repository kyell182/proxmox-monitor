// How long something has been running.

import { useEffect, useState } from 'react'

const TICK_MS = 1000
const SECONDS_PER_MINUTE = 60
const MINUTES_PER_HOUR = 60

const two = (value: number) => String(value).padStart(2, '0')

/** As on a stopwatch: 4:07, or 1:02:09 from an hour on. */
function clock(seconds: number): string {
  const minutes = Math.floor(seconds / SECONDS_PER_MINUTE)
  const rest = two(seconds % SECONDS_PER_MINUTE)
  if (minutes < MINUTES_PER_HOUR) return `${minutes}:${rest}`
  return `${Math.floor(minutes / MINUTES_PER_HOUR)}:${two(minutes % MINUTES_PER_HOUR)}:${rest}`
}

/** How long a proposal is being carried out, counting on while it is on screen. */
export function ElapsedTime({ since }: { since: number }) {
  const [now, setNow] = useState(() => Date.now())
  useEffect(() => {
    const timer = setInterval(() => setNow(Date.now()), TICK_MS)
    return () => clearInterval(timer)
  }, [])
  // The clock of the browser can be a little behind the one of the server.
  return <p className="muted">Al {clock(Math.max(Math.floor(now / TICK_MS) - since, 0))} bezig</p>
}
