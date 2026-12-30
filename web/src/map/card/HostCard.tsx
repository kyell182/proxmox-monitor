// The info card of a server.

import { Meter } from '../../guests/Meter'
import { formatBytes, formatPercent, formatUptime } from '../../shared/formatFigures'
import type { ClusterNode, Site } from '../../sites/site'
import { storageFraction } from '../../sites/summarizeSite'
import { findProblems } from '../boxes/boxProblems'
import { FactList } from './FactList'
import { CardHead } from './CardHead'
import { CardProblems } from './CardProblems'
import { storageOf } from './cardFacts'

function HostStorage({ site, node }: { site: Site; node: ClusterNode }) {
  const storages = storageOf(site, node.name)
  if (storages.length === 0) return null
  return (
    <div>
      <h3>Opslag</h3>
      {storages.map((storage) => (
        <div key={storage.id} className="map-card__storage">
          <span>{storage.name} <span className="muted">{formatBytes(storage.usedBytes)} van {formatBytes(storage.totalBytes)}</span></span>
          <Meter label={`Opslag ${storage.name}`} fraction={storageFraction(storage)} />
        </div>
      ))}
    </div>
  )
}

function hostRows(node: ClusterNode): [string, string | null][] {
  return [
    ['Staat aan', formatUptime(node.uptimeSeconds)],
    ['Processor', formatPercent(node.cpu)],
    ['Geheugen', formatPercent(node.memory)],
  ]
}

export function HostCard({ site, node }: { site: Site; node: ClusterNode }) {
  return (
    <>
      <CardHead name={node.name} state={node.isOnline ? 'Server' : 'Server onbereikbaar'} />
      <CardProblems problem={findProblems(site).node(node.name)} />
      {node.isOnline && <FactList rows={hostRows(node)} />}
      <HostStorage site={site} node={node} />
    </>
  )
}
