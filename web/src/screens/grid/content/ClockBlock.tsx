// A block with date and time.

import { useEffect, useState } from 'react'

export function ClockBlock() {
  const [now, setNow] = useState(() => new Date())
  useEffect(() => {
    const timer = setInterval(() => setNow(new Date()), 1000)
    return () => clearInterval(timer)
  }, [])
  return (
    <section className="card screen-tile-clock">
      <strong>{now.toLocaleTimeString('nl-BE', { hour: '2-digit', minute: '2-digit' })}</strong>
      <span className="muted">{now.toLocaleDateString('nl-BE', { weekday: 'long', day: 'numeric', month: 'long' })}</span>
    </section>
  )
}
