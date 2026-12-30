// Choosing an own start and end.

import { useState, type FormEvent } from 'react'
import type { ChartRange } from '../chart/chartGeometry'
import { refusal } from './period'

const MILLISECONDS_PER_MINUTE = 60_000

/** The form of a datetime field: local time without seconds. */
function toField(seconds: number): string {
  const date = new Date(seconds * 1000)
  return new Date(date.getTime() - date.getTimezoneOffset() * MILLISECONDS_PER_MINUTE).toISOString().slice(0, 16)
}

const fromField = (text: string) => Math.floor(new Date(text).getTime() / 1000)

export function CustomPeriod({ initial, onChoose }: { initial: ChartRange; onChoose: (range: ChartRange) => void }) {
  const [start, setStart] = useState(() => toField(initial.start))
  const [end, setEnd] = useState(() => toField(initial.end))
  const [problem, setProblem] = useState<string | null>(null)

  function submit(event: FormEvent) {
    event.preventDefault()
    const range = { start: fromField(start), end: fromField(end) }
    const reason = refusal(range, Math.floor(Date.now() / 1000))
    setProblem(reason)
    if (!reason) onChoose(range)
  }

  return (
    <form className="period-form" onSubmit={submit} noValidate>
      <label>Van<input type="datetime-local" value={start} onChange={(event) => setStart(event.target.value)} /></label>
      <label>Tot<input type="datetime-local" value={end} onChange={(event) => setEnd(event.target.value)} /></label>
      <button className="primary">Toon</button>
      {problem && <p className="alert" role="alert">{problem}</p>}
    </form>
  )
}
