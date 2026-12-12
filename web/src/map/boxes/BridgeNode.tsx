import { Handle, Position, type NodeProps } from '@xyflow/react'
import type { BridgeData } from './mapTypes'

export function BridgeNode({ data }: NodeProps) {
  const bridge = data as BridgeData
  return (
    <div className="map-node map-node--bridge">
      <Handle type="target" position={Position.Left} />
      <span className="map-node__kind">Brug</span>
      <strong>{bridge.name}</strong>
      <span className="map-node__line">{bridge.address ?? 'zonder adres'}</span>
      {bridge.ports.length > 0 && <span className="map-node__line">via {bridge.ports.join(', ')}</span>}
      <Handle type="source" position={Position.Right} />
    </div>
  )
}
