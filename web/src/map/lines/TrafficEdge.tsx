import { BaseEdge, EdgeLabelRenderer, getBezierPath, type EdgeProps } from '@xyflow/react'
import { formatRate } from '../../shared/formatFigures'
import type { TrafficData } from '../mapTypes'
import { vlanColor } from './vlanColor'

const LABEL_DISTANCE = 90

export function TrafficEdge({ sourceX, sourceY, targetX, targetY, sourcePosition, targetPosition, data }: EdgeProps) {
  const traffic = data as TrafficData
  const [path] = getBezierPath({ sourceX, sourceY, targetX, targetY, sourcePosition, targetPosition })
  // Close to the box it points at, so the labels of the lines of one bridge do not pile up in its middle.
  const labelX = targetX - LABEL_DISTANCE
  const labelY = targetY
  const style = { stroke: vlanColor(traffic.vlan), strokeWidth: traffic.isActive ? 2.5 : 1.5, opacity: traffic.isActive ? 1 : 0.45 }
  return (
    <>
      <BaseEdge path={path} style={style} className={traffic.isActive ? 'map-edge--flowing' : ''} />
      <EdgeLabelRenderer>
        <div className="map-edge__label nodrag nopan" style={{ transform: `translate(-50%, -50%) translate(${labelX}px, ${labelY}px)` }}>
          {traffic.vlan !== null && <span className="map-edge__vlan" style={{ background: vlanColor(traffic.vlan) }}>VLAN {traffic.vlan}</span>}
          {traffic.bitsPerSecond !== null && <span>{formatRate(traffic.bitsPerSecond)}</span>}
        </div>
      </EdgeLabelRenderer>
    </>
  )
}
