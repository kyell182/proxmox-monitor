import { Meter } from '../guests/Meter'
import { formatUptime } from '../shared/formatFigures'
import type { ClusterNode } from '../sites/site'

function NodeRow({ node }: { node: ClusterNode }) {
  return (
    <tr className={node.isOnline ? undefined : 'guest-row--stopped'}>
      <td><strong>{node.name}</strong></td>
      <td><span className={`status status--${node.isOnline ? 'running' : 'stopped'}`}>{node.isOnline ? 'Aan' : 'Onbereikbaar'}</span></td>
      <td><Meter label={`Processor van ${node.name}`} fraction={node.cpu} isAvailable={node.isOnline} /></td>
      <td><Meter label={`Geheugen van ${node.name}`} fraction={node.memory} isAvailable={node.isOnline} /></td>
      <td className="mono">{node.isOnline ? formatUptime(node.uptimeSeconds) : '–'}</td>
    </tr>
  )
}

export function NodeList({ nodes }: { nodes: ClusterNode[] }) {
  return (
    <section className="card" aria-labelledby="nodes-title">
      <h2 id="nodes-title">Servers</h2>
      <div className="table-scroll">
        <table className="guest-table">
          <thead>
            <tr><th>Naam</th><th>Status</th><th>Processor</th><th>Geheugen</th><th>Aan sinds</th></tr>
          </thead>
          <tbody>{nodes.map((node) => <NodeRow key={node.name} node={node} />)}</tbody>
        </table>
      </div>
    </section>
  )
}
