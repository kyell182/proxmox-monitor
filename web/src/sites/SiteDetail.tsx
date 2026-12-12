import { Suspense, lazy, useState } from 'react'
import type { AttentionItem } from '../attention/attention'
import { AttentionList } from '../attention/AttentionList'
import { GuestSection } from '../guests/GuestSection'
import { HistoryChart } from '../history/HistoryChart'
import { NodeList } from '../nodes/NodeList'
import { StorageList } from '../storage/StorageList'
import type { Site } from './site'
import { summarizeSite } from './summarizeSite'

// The map library is only downloaded when the map is opened.
const TrafficMap = lazy(() => import('../map/TrafficMap').then((module) => ({ default: module.TrafficMap })))

type View = 'overview' | 'map'

const VIEWS: { value: View; label: string }[] = [
  { value: 'overview', label: 'Overzicht' },
  { value: 'map', label: 'Kaart' },
]

interface SiteDetailProps {
  site: Site
  attention: AttentionItem[]
  onBack: () => void
}

function ViewSwitch({ view, onChange }: { view: View; onChange: (view: View) => void }) {
  return (
    <div className="actions" role="group" aria-label="Weergave">
      {VIEWS.map(({ value, label }) => (
        <button key={value} className={`small ${view === value ? 'outline-accent' : ''}`} aria-pressed={view === value} onClick={() => onChange(value)}>
          {label}
        </button>
      ))}
    </div>
  )
}

export function SiteDetail({ site, attention, onBack }: SiteDetailProps) {
  const [view, setView] = useState<View>('overview')
  const summary = summarizeSite(site)
  return (
    <div className="page">
      <button className="quiet small" onClick={onBack}>← Alle locaties</button>
      <h1>{site.name}</h1>
      <p className="muted">{site.nodes.length} {site.nodes.length === 1 ? 'server' : 'servers'} · {summary.running} aan · {summary.stopped} uit</p>
      <ViewSwitch view={view} onChange={setView} />
      <AttentionList items={attention} showSite={false} />
      {view === 'map' ? (
        <Suspense fallback={<p className="muted">Kaart laden…</p>}>
          <TrafficMap site={site} />
        </Suspense>
      ) : (
        <>
          <HistoryChart siteId={site.id} />
          <NodeList nodes={site.nodes} />
          <StorageList storage={site.storage} />
          <GuestSection guests={site.guests} />
        </>
      )}
    </div>
  )
}
