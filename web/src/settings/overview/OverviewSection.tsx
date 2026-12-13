import './overview.css'
import { useValue } from '../useValue'
import { readOverview } from './overviewApi'

/** What is on and, for what is off, how to turn it on. */
export function OverviewSection() {
  const { value: features, error } = useValue(readOverview)
  return (
    <section className="card">
      <h2>Wat staat aan</h2>
      {error && <p className="alert">{error}</p>}
      <ul className="overview">
        {features?.map(({ title, isOn, note }) => (
          <li key={title}>
            <strong>{title}</strong>
            <span className={isOn ? 'overview__state overview__state--on' : 'overview__state'}>{isOn ? 'Aan' : 'Uit'}</span>
            <span className="muted">{note}</span>
          </li>
        ))}
      </ul>
      <p className="muted">Wat in <code>.env</code> of <code>server/.env</code> staat, verander je op de server van de monitor. Daarna: <code>docker compose up -d</code>.</p>
    </section>
  )
}
