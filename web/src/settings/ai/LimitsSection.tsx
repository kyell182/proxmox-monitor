// How much one proposal may ask for.

import { useState, type FormEvent } from 'react'
import { AttemptMessage } from '../AttemptMessage'
import { useAttempt } from '../useAttempt'
import { useValue } from '../useValue'
import { LIMIT_FIELDS, readLimits, saveLimits, type Limits, type LimitsView } from './limits'

function LimitsForm({ allowed, onSaved }: { allowed: LimitsView; onSaved: () => void }) {
  const [limits, setLimits] = useState<Limits>(allowed)
  const { message, clear, attempt } = useAttempt()
  const change = (key: keyof Limits, value: number) => { setLimits({ ...limits, [key]: value }); clear() }
  const save = (event: FormEvent) => {
    event.preventDefault()
    void attempt(async () => { await saveLimits(limits); onSaved() }, 'Opgeslagen.')
  }
  return (
    <form className="form" onSubmit={save}>
      {LIMIT_FIELDS.map(({ key, label }) => (
        <label key={key}>{label}<input type="number" required min={1} max={allowed.highest[key]} value={limits[key] || ''} onChange={(event) => change(key, Number(event.target.value))} /></label>
      ))}
      <AttemptMessage message={message} />
      <div className="actions"><button type="submit" className="primary small">Grenzen opslaan</button></div>
    </form>
  )
}

function FixedLimits({ allowed }: { allowed: LimitsView }) {
  return (
    <>
      <p>Vastgezet in <code>server/.env</code>. Haal de regels <code>ACTIONS_MAX_…</code> daar weg om het hier in te stellen.</p>
      <ul>{LIMIT_FIELDS.map(({ key, label }) => <li key={key}>{label}: {allowed[key]}</li>)}</ul>
    </>
  )
}

/** Only shown when this monitor carries out proposals itself. */
export function LimitsSection() {
  const { value: allowed, error, reload } = useValue(readLimits)
  if (!allowed && !error) return null
  return (
    <section className="card">
      <h2>Hoeveel de AI in één keer mag vragen</h2>
      <p className="muted">Voor grotere hardware kan dit hoger. Of iets echt past, controleert de monitor apart: hij weigert wat de server of de opslag vol zou zetten. Locaties met een agent hebben hun eigen grenzen in <code>agent.env</code>.</p>
      {error && <p className="alert">{error}</p>}
      {allowed?.fromEnvironment && <FixedLimits allowed={allowed} />}
      {allowed && !allowed.fromEnvironment && <LimitsForm allowed={allowed} onSaved={() => void reload()} />}
    </section>
  )
}
