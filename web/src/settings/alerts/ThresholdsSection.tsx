import { useState, type FormEvent } from 'react'
import { useValue } from '../useValue'
import type { Thresholds } from './alerts'
import { readThresholds, saveThresholds } from './alertsApi'

function ThresholdsForm({ stored }: { stored: Thresholds }) {
  const [fields, setFields] = useState(stored)
  const [message, setMessage] = useState<{ text: string; isError: boolean } | null>(null)
  const submit = async (event: FormEvent) => {
    event.preventDefault()
    try {
      await saveThresholds(fields)
      setMessage({ text: 'Opgeslagen', isError: false })
    } catch (failure) {
      setMessage({ text: (failure as Error).message, isError: true })
    }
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
      {message && <p className={message.isError ? 'alert' : 'settings__ok'}>{message.text}</p>}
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
