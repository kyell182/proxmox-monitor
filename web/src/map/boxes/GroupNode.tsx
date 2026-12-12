import { Handle, Position, type NodeProps } from '@xyflow/react'
import { formatRate } from '../../shared/formatFigures'
import type { GroupData } from '../mapTypes'

/** The box around guests that belong together. */
export function GroupNode({ data }: NodeProps) {
  const group = data as GroupData
  return (
    <div className="map-group" style={{ borderColor: group.color }}>
      <Handle type="target" position={Position.Left} />
      <span className="map-group__title">
        <span className="map-group__swatch" style={{ background: group.color }} />
        <strong>{group.title}</strong>
        <span className="muted">{group.guestCount} {group.guestCount === 1 ? 'gast' : 'gasten'} · {formatRate(group.bitsPerSecond)}</span>
      </span>
    </div>
  )
}
