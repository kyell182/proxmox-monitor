import { useState } from 'react'
import type { Guest } from '../sites/site'
import { GuestTable } from './GuestTable'

type GuestFilter = 'all' | 'running' | 'stopped'

const FILTERS: { value: GuestFilter; label: string }[] = [
  { value: 'all', label: 'Alles' },
  { value: 'running', label: 'Aan' },
  { value: 'stopped', label: 'Uit' },
]

export function GuestSection({ guests }: { guests: Guest[] }) {
  const [filter, setFilter] = useState<GuestFilter>('all')
  const shown = guests.filter((guest) => filter === 'all' || guest.status === filter)
  return (
    <section className="card">
      <div className="actions" role="group" aria-label="Filter">
        {FILTERS.map(({ value, label }) => (
          <button key={value} className={`small ${filter === value ? 'outline-accent' : ''}`} aria-pressed={filter === value} onClick={() => setFilter(value)}>
            {label}
          </button>
        ))}
      </div>
      <GuestTable guests={shown} />
    </section>
  )
}
