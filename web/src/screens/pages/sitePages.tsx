import { Suspense, lazy, type ReactNode } from 'react'
import { GuestTable } from '../../guests/GuestTable'
import { BackupPanel } from '../../hardware/BackupPanel'
import { DiskList } from '../../hardware/DiskList'
import { PoolList } from '../../hardware/PoolList'
import { HistoryChart } from '../../history/HistoryChart'
import { METRICS } from '../../history/metrics'
import { NodeList } from '../../nodes/NodeList'
import type { Guest, Site } from '../../sites/site'
import { StorageList } from '../../storage/StorageList'
import { inParts, mapParts } from './guestParts'

const TrafficMap = lazy(() => import('../../map/TrafficMap').then((module) => ({ default: module.TrafficMap })))

export type SitePanel = 'servers' | 'storage' | 'guests' | 'history' | 'map' | 'disks' | 'backups'

/** One screenful of a panel. */
export interface Part {
  key: string
  title: string
  content: ReactNode
  /** The map measures itself on screen, which goes wrong inside an enlarged page; it fits itself anyway. */
  keepsOwnSize?: boolean
}

/** Set on a screen that shows one page at a time: what does not fit is spread over more pages. */
export interface Paging {
  rows: number
}

const map = (site: Site, only?: string[]) => (
  <Suspense fallback={<p className="muted">Kaart laden…</p>}><TrafficMap site={site} only={only} isFixed /></Suspense>
)

const table = (guests: Guest[]) => <section className="card"><GuestTable guests={guests} /></section>

const WHOLE: Record<SitePanel, (site: Site) => ReactNode> = {
  servers: (site) => <NodeList nodes={site.nodes} />,
  storage: (site) => <StorageList storage={site.storage} />,
  guests: (site) => table(site.guests),
  history: (site) => <HistoryChart site={site} isFixed />,
  map: (site) => map(site),
  disks: (site) => site.hardware && <><DiskList disks={site.hardware.disks} /><PoolList pools={site.hardware.pools} /></>,
  backups: (site) => site.hardware && <BackupPanel hardware={site.hardware} />,
}

function numbered(label: string, contents: ReactNode[]): Part[] {
  const of = (index: number) => (contents.length > 1 ? ` (${index + 1} van ${contents.length})` : '')
  return contents.map((content, index) => ({ key: String(index), title: `${label}${of(index)}`, content }))
}

const SPLIT: Partial<Record<SitePanel, (site: Site, label: string, paging: Paging) => Part[]>> = {
  guests: (site, label, { rows }) => numbered(label, inParts(site.guests, rows).map(table)),
  map: (site, label) => numbered(label, mapParts(site).map((only) => map(site, only))),
  history: (site, label) =>
    METRICS.map((metric) => ({ key: metric.key, title: `${label}: ${metric.label}`, content: <HistoryChart site={site} metricKey={metric.key} isFixed /> })),
}

export function sitePages(panel: SitePanel, label: string, site: Site, paging: Paging | null): Part[] {
  const split = paging ? SPLIT[panel] : undefined
  const parts = split ? split(site, label, paging!) : [{ key: 'all', title: label, content: WHOLE[panel](site) }]
  return parts.map((part) => ({
    ...part,
    key: `${panel}-${site.id}-${part.key}`,
    title: `${site.name} · ${part.title}`,
    keepsOwnSize: panel === 'map',
  }))
}
