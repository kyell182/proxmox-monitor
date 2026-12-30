// Processor, memory, version and certificate per server.

import { formatBytes, formatPercent } from '../shared/formatFigures'
import type { NodeInfo } from './hardware'

function rows(node: NodeInfo): [string, string][] {
  const expires = node.certificateExpiresAt
  return [
    ['Processor', `${node.cpuModel} (${node.cpuThreads} threads)`],
    ['Geheugen', formatBytes(node.memoryBytes)],
    ['Swap in gebruik', formatPercent(node.swapUsed)],
    ['Systeemschijf', `${formatPercent(node.rootUsed)} vol`],
    ['Belasting (1 min)', node.loadAverage.toLocaleString('nl-BE')],
    ['Proxmox', node.version || 'onbekend'],
    ['Kernel', node.kernel || 'onbekend'],
    ['Certificaat tot', expires ? new Date(expires * 1000).toLocaleDateString('nl-BE') : 'onbekend'],
    ['Mislukte diensten', node.failedServices.join(', ') || 'geen'],
  ]
}

export function ServerFacts({ nodes }: { nodes: NodeInfo[] }) {
  return (
    <>
      {nodes.map((node) => (
        <section key={node.node} className="card">
          <h2>{node.node}</h2>
          <dl className="hardware__facts">
            {rows(node).map(([label, value]) => (
              <div key={label} className="list-row">
                <dt className="muted">{label}</dt>
                <dd>{value}</dd>
              </div>
            ))}
          </dl>
        </section>
      ))}
    </>
  )
}
