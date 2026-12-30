// The servers of a location.

import { Meter } from '../guests/Meter'
import { formatBytes, formatCount, formatUptime } from '../shared/formatFigures'
import type { ClusterNode } from '../sites/site'

function NodeRow({ node }: { node: ClusterNode }) {
  return (
    <tr className={node.isOnline ? undefined : 'guest-row--stopped'}>
      <td><strong>{node.name}</strong></td>
      <td><span className={`status status--${node.isOnline ? 'running' : 'stopped'}`}>{node.isOnline ? 'Aan' : 'Onbereikbaar'}</span></td>
      <td>
        <Meter label={`Processor van ${node.name}`} fraction={node.cpu} isAvailable={node.isOnline} />
        {node.threads ? <span className="muted meter__note">van {formatCount(node.threads, 'thread')}</span> : null}
      </td>
      <td>
        <Meter label={`Geheugen van ${node.name}`} fraction={node.memory} isAvailable={node.isOnline} />
        {node.memoryBytes ? <span className="muted meter__note">{formatBytes(node.memory * node.memoryBytes)} van {formatBytes(node.memoryBytes)}</span> : null}
      </td>
      <td className="mono">{node.isOnline ? formatUptime(node.uptimeSeconds) : '–'}</td>
    </tr>
  )
}

export function NodeList({ nodes }: { nodes: ClusterNode[] }) {
  return (
    <section className="card" aria-labelledby="nodes-title">
      <h2 id="nodes-title">Servers</h2>
      <div className="table-scroll">
        <table className="guest-table guest-table--nodes">
          <thead>
            <tr><th>Naam</th><th>Status</th><th>Processor</th><th>Geheugen</th><th>Aan sinds</th></tr>
          </thead>
          <tbody>{nodes.map((node) => <NodeRow key={node.name} node={node} />)}</tbody>
        </table>
      </div>
    </section>
  )
}
