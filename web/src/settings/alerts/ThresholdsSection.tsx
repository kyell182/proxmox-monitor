// From when memory and storage count as full.

import { useState, type FormEvent } from 'react'
import { AttemptMessage } from '../AttemptMessage'
import { useAttempt } from '../useAttempt'
import { useValue } from '../useValue'
import type { Thresholds } from './alerts'
import { readThresholds, saveThresholds } from './alertsApi'

function ThresholdsForm({ stored }: { stored: Thresholds }) {
  const [fields, setFields] = useState(stored)
  const { message, attempt } = useAttempt()
  const submit = (event: FormEvent) => {
    event.preventDefault()
    void attempt(() => saveThresholds(fields), 'Opgeslagen')
  }
  const field = (label: string, key: keyof Thresholds) => (
    <label>{label}<input required type="number" min={50} max={100} value={fields[key]} onChange={(event) => setFields({ ...fields, [key]: Number(event.target.value) })} /></label>
  )
  return (
    <form className="form" onSubmit={submit}>
      <div className="form-grid">
        {field('Geheugen vol vanaf (%)', 'memoryPercent')}
        {field('Opslag vol vanaf (%)', 'storagePercent')}
      </div>
      <AttemptMessage message={message} />
      <div className="actions"><button type="submit" className="small">Grenzen opslaan</button></div>
    </form>
  )
}

/** These count for the page and the screens as well, so they never disagree with the e-mails. */
export function ThresholdsSection() {
  const { value, error } = useValue(readThresholds)
  return (
    <section className="card">
      <h2>Grenzen</h2>
      <p className="muted">Vanaf wanneer iets een probleem is. Dit geldt voor de pagina, de schermen en de mail.</p>
      {error && <p className="alert">{error}</p>}
      {value && <ThresholdsForm stored={value} />}
    </section>
  )
}
