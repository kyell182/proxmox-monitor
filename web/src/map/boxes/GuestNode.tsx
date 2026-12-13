import { Handle, Position, type NodeProps } from '@xyflow/react'
import { GuestChips } from './GuestChips'
import { tagLabel } from '../../tags/readTags'
import type { GuestData } from '../mapTypes'
import { NodeIcon } from './NodeIcon'
import { ProblemBadge } from './ProblemBadge'

function GuestTags({ guest }: { guest: GuestData }) {
  if (!guest.alwaysOn && !guest.vlans && guest.tags.length === 0) return null
  return (
    <span className="map-node__tags">
      {guest.vlans && <span className="map-tag map-tag--vlan">{guest.vlans}</span>}
      {guest.alwaysOn && <span className="map-tag map-tag--locked">🔒 altijd aan</span>}
      {guest.tags.map((tag) => <span key={tag} className="map-tag">{tagLabel(tag).text}</span>)}
    </span>
  )
}

export function GuestNode({ data, parentId }: NodeProps) {
  const guest = data as GuestData
  const isRunning = guest.status === 'running'
  const state = `${isRunning ? '' : 'map-node--off'} ${guest.problem ? `map-node--${guest.problem.severity}` : ''}`
  return (
    <div className={`map-node map-node--guest ${state}`}>
      {/* A guest in a group has no line of its own. */}
      <Handle className={parentId ? 'map-node__flow' : ''} type="target" position={Position.Left} />
      <ProblemBadge problem={guest.problem} />
      <div className="map-node__head">
        <NodeIcon kind={guest.kind} />
        <div className="map-node__title">
          <strong>{guest.name}</strong>
          <span className="map-node__line">
            <span className={`map-dot ${isRunning ? 'map-dot--on' : ''}`} />
            {guest.kind === 'vm' ? 'VM' : 'Container'} · {isRunning ? 'aan' : 'uit'}
          </span>
        </div>
      </div>
      <GuestTags guest={guest} />
      <GuestChips guest={guest} />
      <Handle className="map-node__flow" type="source" id="flow-out" position={Position.Right} />
      <Handle className="map-node__flow" type="target" id="flow-in" position={Position.Right} />
    </div>
  )
}
