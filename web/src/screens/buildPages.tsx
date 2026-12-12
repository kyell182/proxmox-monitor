import { Suspense, lazy, type ReactNode } from 'react'
import { AttentionList } from '../attention/AttentionList'
import { collectAttention } from '../attention/collectAttention'
import { GuestTable } from '../guests/GuestTable'
import { BackupPanel } from '../hardware/BackupPanel'
import { DiskList } from '../hardware/DiskList'
import { PoolList } from '../hardware/PoolList'
import { HistoryChart } from '../history/HistoryChart'
import { NodeList } from '../nodes/NodeList'
import { SiteCard } from '../sites/SiteCard'
import type { Site } from '../sites/site'
import { StorageList } from '../storage/StorageList'
import { PANELS, type PanelKey, type ScreenData } from './screen'

const TrafficMap = lazy(() => import('../map/TrafficMap').then((module) => ({ default: module.TrafficMap })))

export interface ScreenPage {
  key: string
  title: string
  content: ReactNode
  /** The map measures itself on screen, which goes wrong inside an enlarged page; it fits itself anyway. */
  keepsOwnSize?: boolean
}

type OverviewPanel = 'attention' | 'locations'

const OVERVIEW: Record<OverviewPanel, (sites: Site[]) => ReactNode> = {
  attention: (sites) => {
    const items = collectAttention(sites)
    return items.length > 0 ? <AttentionList items={items} /> : <p className="card">Alles is in orde.</p>
  },
  locations: (sites) => (
    <div className="site-grid">
      {sites.map((site) => <SiteCard key={site.id} site={site} attention={site.attention} onOpen={() => undefined} />)}
    </div>
  ),
}

const PER_SITE: Record<Exclude<PanelKey, OverviewPanel>, (site: Site) => ReactNode> = {
  servers: (site) => <NodeList nodes={site.nodes} />,
  storage: (site) => <StorageList storage={site.storage} />,
  guests: (site) => <section className="card"><GuestTable guests={site.guests} /></section>,
  history: (site) => <HistoryChart site={site} isFixed />,
  map: (site) => <Suspense fallback={<p className="muted">Kaart laden…</p>}><TrafficMap site={site} /></Suspense>,
  disks: (site) => site.hardware && <><DiskList disks={site.hardware.disks} /><PoolList pools={site.hardware.pools} /></>,
  backups: (site) => site.hardware && <BackupPanel hardware={site.hardware} />,
}

function isOverview(panel: PanelKey): panel is OverviewPanel {
  return panel === 'attention' || panel === 'locations'
}

/** The chosen panels in order: those over all locations once, the others once per location. */
export function buildPages({ screen, sites }: ScreenData): ScreenPage[] {
  return PANELS.filter(({ key }) => screen.panels.includes(key)).flatMap<ScreenPage>(({ key, label }) => {
    if (isOverview(key)) return [{ key, title: label, content: OVERVIEW[key](sites) }]
    return sites.map((site) => ({ key: `${key}-${site.id}`, title: `${site.name} · ${label}`, content: PER_SITE[key](site), keepsOwnSize: key === 'map' }))
  })
}
