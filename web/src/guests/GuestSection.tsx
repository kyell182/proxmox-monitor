import { useState } from 'react'
import type { Guest } from '../sites/site'
import { GuestTable } from './GuestTable'

type GuestFilter = 'all' | 'running' | 'stopped'

const FILTERS: { value: GuestFilter; label: string }[] = [
  { value: 'all', label: 'Alles' },
  { value: 'running', label: 'Aan' },
  { value: 'stopped', label: 'Uit' },
]

// With more machines than this, looking one up beats scrolling.
const SEARCH_FROM = 16

const isFound = (guest: Guest, wanted: string) => [guest.name, ...guest.tags].some((text) => text.toLowerCase().includes(wanted))

export function GuestSection({ guests }: { guests: Guest[] }) {
  const [filter, setFilter] = useState<GuestFilter>('all')
  const [wanted, setWanted] = useState('')
  const sought = wanted.trim().toLowerCase()
  const shown = guests.filter((guest) => (filter === 'all' || guest.status === filter) && isFound(guest, sought))
  return (
    <section className="card">
      <div className="actions" role="group" aria-label="Filter">
        {FILTERS.map(({ value, label }) => (
          <button key={value} className={`small ${filter === value ? 'outline-accent' : ''}`} aria-pressed={filter === value} onClick={() => setFilter(value)}>
            {label}
          </button>
        ))}
        {guests.length >= SEARCH_FROM && (
          <input type="search" className="guest-search" aria-label="Zoek een machine" placeholder="Zoek op naam of tag"
            value={wanted} onChange={(event) => setWanted(event.target.value)} />
        )}
      </div>
      <GuestTable guests={shown} />
      {shown.length === 0 && sought !== '' && <p className="muted">Geen machine met “{wanted.trim()}” in de naam of een tag.</p>}
    </section>
  )
}
