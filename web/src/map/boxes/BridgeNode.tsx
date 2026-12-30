// The box of a network bridge.

import { Handle, Position, type NodeProps } from '@xyflow/react'
import type { BridgeData } from '../mapTypes'
import { NodeIcon } from './NodeIcon'

export function BridgeNode({ data }: NodeProps) {
  const bridge = data as BridgeData
  return (
    <div className="map-node map-node--bridge">
      <Handle type="target" position={Position.Left} />
      <div className="map-node__head">
        <NodeIcon kind="bridge" />
        <div className="map-node__title">
          <strong>{bridge.name}</strong>
          <span className="map-node__line">Brug{bridge.ports.length > 0 && ` · via ${bridge.ports.join(', ')}`}</span>
        </div>
      </div>
      <span className="map-chips">
        <span className="map-chip">{bridge.address ?? 'zonder adres'}</span>
        <span className="map-chip">{bridge.guestCount} aangesloten</span>
      </span>
      <Handle type="source" position={Position.Right} />
    </div>
  )
}
