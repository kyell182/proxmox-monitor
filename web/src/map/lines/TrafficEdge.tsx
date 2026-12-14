import { BaseEdge, EdgeLabelRenderer, getBezierPath, type EdgeProps } from '@xyflow/react'
import { useContext, useState } from 'react'
import { formatDownload, formatTotal, formatUpload, type Rates } from '../../shared/formatFigures'
import type { TrafficData } from '../mapTypes'
import { dotSeconds, lineWidth } from './lineStrength'
import { ArrivalGlow } from './motions/ArrivalGlow'
import { LineMotion } from './motions/LineMotion'
import { lineStreams } from './motions/streams'
import { labelSpot, type Box } from './shortestEnds'
import { LineStyleContext } from './style/LineStyleContext'
import { useShortestEnds } from './useShortestEnds'
import { useBox } from './useBox'
import { TRUNK_COLOR, vlanColor } from './vlanColor'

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

/** What moves over a line with traffic on it, in the style that was chosen. */
function Traffic({ traffic, path, color, into }: { traffic: TrafficData; path: string; color: string; into: Box | null }) {
  const { style } = useContext(LineStyleContext)
  const bits = traffic.bitsPerSecond ?? 0
  const streams = lineStreams({ rates: traffic.rates ?? null, bitsPerSecond: bits, color, isColored: traffic.isTrunk || traffic.vlan !== null }, style)
  return (
    <>
      <LineMotion motion={style.motion} path={path} streams={streams} />
      {style.arrival && into && streams[0] && <ArrivalGlow box={into} color={streams[0].color} tripSeconds={dotSeconds(streams[0].bitsPerSecond)} />}
    </>
  )
}

export function TrafficEdge({ source, target, data, ...given }: EdgeProps) {
  const traffic = data as TrafficData
  const ends = useShortestEnds(source, target, given)
  const into = useBox(target)
  const [isHovered, setIsHovered] = useState(false)
  const [path] = getBezierPath(ends)
  const bits = traffic.bitsPerSecond ?? 0
  const plainOpacity = traffic.isActive ? 0.6 : 0.35
  const color = traffic.isTrunk ? TRUNK_COLOR : vlanColor(traffic.vlan)
  const label = labelSpot(ends)
  return (
    <>
      <g className={traffic.isFaded ? 'map-faded' : ''} onMouseEnter={() => setIsHovered(true)} onMouseLeave={() => setIsHovered(false)}>
        <BaseEdge path={path} style={{ stroke: color, strokeWidth: lineWidth(bits), opacity: traffic.vlan === null ? plainOpacity : VLAN_OPACITY }} />
        {traffic.isActive && <Traffic traffic={traffic} path={path} color={color} into={into} />}
      </g>
      <TrafficLabel traffic={traffic} x={label.x} y={label.y} isDetailed={isHovered || Boolean(traffic.isPointed)} />
    </>
  )
}
