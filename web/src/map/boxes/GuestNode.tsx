import { Handle, Position, type NodeProps } from '@xyflow/react'
import type { GuestData } from './mapTypes'

export function GuestNode({ data }: NodeProps) {
  const guest = data as GuestData
  const isRunning = guest.status === 'running'
  return (
    <div className={`map-node map-node--guest ${isRunning ? '' : 'map-node--off'}`}>
      <Handle type="target" position={Position.Left} />
      <span className="map-node__kind">{guest.kind === 'vm' ? 'VM' : 'Container'}{guest.alwaysOn ? ' · altijd aan' : ''}</span>
      <strong>{guest.name}</strong>
      <span className="map-node__line">{isRunning ? 'Aan' : 'Uit'}</span>
      <Handle className="map-node__flow" type="source" id="flow-out" position={Position.Right} />
      <Handle className="map-node__flow" type="target" id="flow-in" position={Position.Right} />
    </div>
  )
}
