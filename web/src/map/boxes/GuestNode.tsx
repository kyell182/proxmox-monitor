import { Handle, Position, type NodeProps } from '@xyflow/react'
import { GuestChips } from './GuestChips'
import type { BoxTag } from './boxTags'
import type { GuestData } from '../mapTypes'
import { tagStyle } from '../../tags/tagStyle'
import { boxTags } from './boxTags'
import { NodeIcon } from './NodeIcon'
import { ProblemBadge } from './ProblemBadge'

/** A VLAN is filled like the label on its line; a tag has an edge in its own colour. */
function TagBadge({ tag }: { tag: BoxTag }) {
  if (tag.kind === 'vlan') return <span className="map-tag map-tag--vlan" style={{ background: tag.color }}>{tag.text}</span>
  return <span className="map-tag tag-badge" style={tagStyle(tag.color)}>{tag.text}</span>
}

function GuestTags({ guest }: { guest: GuestData }) {
  const { shown, hidden } = boxTags(guest)
  if (shown.length === 0 && hidden === 0) return null
  return (
    <span className="map-node__tags">
      {shown.map((tag) => <TagBadge key={tag.text} tag={tag} />)}
      {hidden > 0 && <span className="map-tag">+{hidden}</span>}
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
