import { BaseEdge, EdgeLabelRenderer, getBezierPath, type EdgeProps } from '@xyflow/react'
import { useState } from 'react'
import { formatDownload, formatTotal, formatUpload, type Rates } from '../../shared/formatFigures'
import type { TrafficData } from '../mapTypes'
import { lineWidth } from './lineStrength'
import { MovingDots } from './MovingDots'
import { TRUNK_COLOR, vlanColor } from './vlanColor'

const LABEL_DISTANCE = 80
// A VLAN's line is drawn stronger, or its colour is lost against the background.
const VLAN_OPACITY = 0.9

/** One figure for the line; both directions once the person points at it. */
function LineRates({ rates, isDetailed }: { rates: Rates; isDetailed: boolean }) {
  if (!isDetailed) return <span>{formatTotal(rates)}</span>
  return (
    <span className="map-edge__rates">
      <span>{formatDownload(rates)}</span>
      <span>{formatUpload(rates)}</span>
    </span>
  )
}

function TrafficLabel({ traffic, x, y, isDetailed }: { traffic: TrafficData; x: number; y: number; isDetailed: boolean }) {
  return (
    <EdgeLabelRenderer>
      <div className={`map-edge__label nodrag nopan ${traffic.isFaded ? 'map-faded' : ''}`} style={{ transform: `translate(-50%, -50%) translate(${x}px, ${y}px)` }}>
        {traffic.vlan !== null && <span className="map-edge__vlan" style={{ background: vlanColor(traffic.vlan) }}>VLAN {traffic.vlan}</span>}
        {traffic.isTrunk && <span className="map-edge__vlan" style={{ background: TRUNK_COLOR, color: 'var(--on-accent)' }}>Trunk</span>}
        {traffic.rates && <LineRates rates={traffic.rates} isDetailed={isDetailed} />}
      </div>
    </EdgeLabelRenderer>
  )
}

export function TrafficEdge({ sourceX, sourceY, targetX, targetY, sourcePosition, targetPosition, data }: EdgeProps) {
  const traffic = data as TrafficData
  const [isHovered, setIsHovered] = useState(false)
  const [path] = getBezierPath({ sourceX, sourceY, targetX, targetY, sourcePosition, targetPosition })
  const bits = traffic.bitsPerSecond ?? 0
  const plainOpacity = traffic.isActive ? 0.6 : 0.35
  const color = traffic.isTrunk ? TRUNK_COLOR : vlanColor(traffic.vlan)
  // Close to the box it points at, so the labels of one bridge do not pile up; never past halfway.
  const labelX = targetX - Math.min(LABEL_DISTANCE, Math.abs(targetX - sourceX) / 2)
  return (
    <>
      <g className={traffic.isFaded ? 'map-faded' : ''} onMouseEnter={() => setIsHovered(true)} onMouseLeave={() => setIsHovered(false)}>
        <BaseEdge path={path} style={{ stroke: color, strokeWidth: lineWidth(bits), opacity: traffic.vlan === null ? plainOpacity : VLAN_OPACITY }} />
        {traffic.isActive && <MovingDots path={path} color={color} bitsPerSecond={bits} />}
      </g>
      <TrafficLabel traffic={traffic} x={labelX} y={targetY} isDetailed={isHovered || Boolean(traffic.isPointed)} />
    </>
  )
}
