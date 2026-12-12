import { useState } from 'react'
import type { AttentionItem } from '../attention/attention'
import { AttentionList } from '../attention/AttentionList'
import { GuestTable } from '../guests/GuestTable'
import { HistoryChart } from '../history/HistoryChart'
import { NodeList } from '../nodes/NodeList'
import { StorageList } from '../storage/StorageList'
import type { Site } from './site'
import { summarizeSite } from './summarizeSite'

type GuestFilter = 'all' | 'running' | 'stopped'

const FILTERS: { value: GuestFilter; label: string }[] = [
  { value: 'all', label: 'Alles' },
  { value: 'running', label: 'Aan' },
  { value: 'stopped', label: 'Uit' },
]

interface SiteDetailProps {
  site: Site
  attention: AttentionItem[]
  onBack: () => void
}

export function SiteDetail({ site, attention, onBack }: SiteDetailProps) {
  const [filter, setFilter] = useState<GuestFilter>('all')
  const summary = summarizeSite(site)
  const shown = site.guests.filter((guest) => filter === 'all' || guest.status === filter)
  return (
    <div className="page">
      <button className="quiet small" onClick={onBack}>← Alle locaties</button>
      <h1>{site.name}</h1>
      <p className="muted">{site.nodes.length} {site.nodes.length === 1 ? 'server' : 'servers'} · {summary.running} aan · {summary.stopped} uit</p>
      <AttentionList items={attention} showSite={false} />
      <HistoryChart siteId={site.id} />
      <NodeList nodes={site.nodes} />
      <StorageList storage={site.storage} />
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
    </div>
  )
}
