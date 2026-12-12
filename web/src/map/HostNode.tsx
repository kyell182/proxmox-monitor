import { Handle, Position, type NodeProps } from '@xyflow/react'
import { formatPercent } from '../shared/formatFigures'
import type { HostData } from './mapTypes'

export function HostNode({ data }: NodeProps) {
  const host = data as HostData
  return (
    <div className={`map-node map-node--host ${host.isOnline ? '' : 'map-node--off'}`}>
      <span className="map-node__kind">Server</span>
      <strong>{host.name}</strong>
      <span className="map-node__line">
        {host.isOnline ? `Processor ${formatPercent(host.cpu)} · Geheugen ${formatPercent(host.memory)}` : 'Onbereikbaar'}
      </span>
      <Handle type="source" position={Position.Right} />
    </div>
  )
}
