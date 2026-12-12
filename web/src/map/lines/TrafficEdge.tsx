import { BaseEdge, EdgeLabelRenderer, getBezierPath, type EdgeProps } from '@xyflow/react'
import { formatRate } from '../../shared/formatFigures'
import type { TrafficData } from '../mapTypes'
import { lineWidth } from './lineStrength'
import { MovingDots } from './MovingDots'
import { TRUNK_COLOR, vlanColor } from './vlanColor'

const LABEL_DISTANCE = 80

function TrafficLabel({ traffic, x, y }: { traffic: TrafficData; x: number; y: number }) {
  return (
    <EdgeLabelRenderer>
      <div className={`map-edge__label nodrag nopan ${traffic.isFaded ? 'map-faded' : ''}`} style={{ transform: `translate(-50%, -50%) translate(${x}px, ${y}px)` }}>
        {traffic.vlan !== null && <span className="map-edge__vlan" style={{ background: vlanColor(traffic.vlan) }}>VLAN {traffic.vlan}</span>}
        {traffic.isTrunk && <span className="map-edge__vlan" style={{ background: TRUNK_COLOR, color: 'var(--on-accent)' }}>Trunk</span>}
        {traffic.bitsPerSecond !== null && <span>{formatRate(traffic.bitsPerSecond)}</span>}
      </div>
    </EdgeLabelRenderer>
  )
}

export function TrafficEdge({ sourceX, sourceY, targetX, targetY, sourcePosition, targetPosition, data }: EdgeProps) {
  const traffic = data as TrafficData
  const [path] = getBezierPath({ sourceX, sourceY, targetX, targetY, sourcePosition, targetPosition })
  const bits = traffic.bitsPerSecond ?? 0
  const color = traffic.isTrunk ? TRUNK_COLOR : vlanColor(traffic.vlan)
  // Close to the box it points at, so the labels of one bridge do not pile up; never past halfway.
  const labelX = targetX - Math.min(LABEL_DISTANCE, Math.abs(targetX - sourceX) / 2)
  return (
    <>
      <g className={traffic.isFaded ? 'map-faded' : ''}>
        <BaseEdge path={path} style={{ stroke: color, strokeWidth: lineWidth(bits), opacity: traffic.isActive ? 0.6 : 0.35 }} />
        {traffic.isActive && <MovingDots path={path} color={color} bitsPerSecond={bits} />}
      </g>
      <TrafficLabel traffic={traffic} x={labelX} y={targetY} />
    </>
  )
}
