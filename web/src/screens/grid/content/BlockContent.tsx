// What goes inside a block, per kind of block.

import { Suspense, lazy, type ReactNode } from 'react'
import { AttentionList } from '../../../attention/AttentionList'
import { collectAttention } from '../../../attention/collectAttention'
import { BackupPanel } from '../../../hardware/BackupPanel'
import { DiskList } from '../../../hardware/DiskList'
import { PoolList } from '../../../hardware/PoolList'
import { NodeList } from '../../../nodes/NodeList'
import { SiteCard } from '../../../sites/SiteCard'
import type { Site } from '../../../sites/site'
import { StorageList } from '../../../storage/StorageList'
import type { Block, BlockKind } from '../../screen'
import { chosenGuests } from '../blocks'
import { ChartBlock } from './ChartBlock'
import { ClockBlock } from './ClockBlock'
import { GuestsBlock } from './GuestsBlock'

const TrafficMap = lazy(() => import('../../../map/TrafficMap').then((module) => ({ default: module.TrafficMap })))

interface Shown {
  block: Block
  /** The locations of this block: one, or all of them. */
  sites: Site[]
  round: number
}

function attention({ sites }: Shown) {
  const items = collectAttention(sites)
  return items.length > 0 ? <AttentionList items={items} /> : <p className="card">Alles is in orde.</p>
}

const ofOne = (draw: (site: Site, shown: Shown) => ReactNode) => (shown: Shown) =>
  shown.sites[0] ? draw(shown.sites[0], shown) : <p className="card muted">Deze locatie is er niet.</p>

const NO_HARDWARE = <p className="card muted">Nog geen gegevens over de hardware.</p>

const CONTENT: Record<BlockKind, (shown: Shown) => ReactNode> = {
  attention,
  locations: ({ sites }) => (
    <div className="site-grid">
      {sites.map((site) => <SiteCard key={site.id} site={site} attention={site.attention} onOpen={() => undefined} />)}
    </div>
  ),
  servers: ofOne((site) => <NodeList nodes={site.nodes} />),
  storage: ofOne((site) => <StorageList storage={site.storage} />),
  guests: ofOne((site, { block, round }) => <GuestsBlock guests={chosenGuests(site, block)} round={round} />),
  history: ofOne((site, { block }) => <ChartBlock site={site} block={block} />),
  map: ofOne((site, { block }) => (
    <Suspense fallback={<p className="muted">Kaart laden…</p>}>
      <TrafficMap site={site} only={chosenGuests(site, block).map((guest) => guest.id)} region={block.region} positions={block.positions} isFixed />
    </Suspense>
  )),
  disks: ofOne((site) => (site.hardware ? <><DiskList disks={site.hardware.disks} /><PoolList pools={site.hardware.pools} /></> : NO_HARDWARE)),
  backups: ofOne((site) => (site.hardware ? <BackupPanel hardware={site.hardware} /> : NO_HARDWARE)),
  text: ({ block }) => <p className="screen-tile-text">{block.text}</p>,
  clock: () => <ClockBlock />,
}

export function BlockContent(shown: Shown) {
  return <>{CONTENT[shown.block.kind](shown)}</>
}
