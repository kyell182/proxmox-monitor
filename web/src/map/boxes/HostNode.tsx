// The box of a server.

import { Handle, Position, type NodeProps } from '@xyflow/react'
import { Meter } from '../../guests/Meter'
import type { HostData } from '../mapTypes'
import { NodeIcon } from './NodeIcon'
import { ProblemBadge } from './ProblemBadge'

function HostLoad({ host }: { host: HostData }) {
  return (
    <div className="map-node__load">
      <span>CPU</span>
      <Meter label={`Processor van ${host.name}`} fraction={host.cpu} />
      <span>RAM</span>
      <Meter label={`Geheugen van ${host.name}`} fraction={host.memory} />
    </div>
  )
}

export function HostNode({ data }: NodeProps) {
  const host = data as HostData
  const state = `${host.isOnline ? '' : 'map-node--off'} ${host.problem ? `map-node--${host.problem.severity}` : ''}`
  return (
    <div className={`map-node map-node--host ${state}`}>
      <ProblemBadge problem={host.problem} />
      <div className="map-node__head">
        <NodeIcon kind="server" />
        <div className="map-node__title">
          <strong>{host.name}</strong>
          <span className="map-node__line">
            <span className={`map-dot ${host.isOnline ? 'map-dot--on' : ''}`} />
            {host.isOnline ? 'Server' : 'Server onbereikbaar'}
          </span>
        </div>
      </div>
      {host.isOnline && <HostLoad host={host} />}
      <span className="map-chips">
        <span className="map-chip">{host.runningGuests} van {host.totalGuests} aan</span>
      </span>
      <Handle type="source" position={Position.Right} />
    </div>
  )
}
