import { BaseEdge, EdgeLabelRenderer, getBezierPath, useInternalNode, type EdgeProps } from '@xyflow/react'
import { useContext } from 'react'
import { formatDownload, formatUpload } from '../../shared/formatFigures'
import type { TrafficData } from '../mapTypes'
import { level, lineOpacity, lineWidth } from './lineStrength'
import { useIsMoving } from './canvas/useIsMoving'
import { useTrack } from './canvas/useTrack'
import { lineStreams } from './motions/streams'
import { labelSpot, type Box } from './shortestEnds'
import { LineStyleContext } from './style/LineStyleContext'
import { TrafficReference } from './TrafficReference'
import { useShortestEnds } from './useShortestEnds'
import { useBox } from './useBox'
import { TRUNK_COLOR, vlanColor } from './vlanColor'

function TrafficLabel({ traffic, x, y }: { traffic: TrafficData; x: number; y: number }) {
  return (
    <EdgeLabelRenderer>
      <div className={`map-edge__label nodrag nopan ${traffic.isFaded ? 'map-faded' : ''}`} style={{ transform: `translate(-50%, -50%) translate(${x}px, ${y}px)` }}>
        {traffic.vlan !== null && <span className="map-edge__vlan" style={{ background: vlanColor(traffic.vlan) }}>VLAN {traffic.vlan}</span>}
        {traffic.isTrunk && <span className="map-edge__vlan" style={{ background: TRUNK_COLOR, color: 'var(--on-accent)' }}>Trunk</span>}
        {traffic.rates && (
          <span className="map-edge__rates">
            <span>{formatDownload(traffic.rates)}</span>
            <span>{formatUpload(traffic.rates)}</span>
          </span>
        )}
      </div>
    </EdgeLabelRenderer>
  )
}

/** What has to move on a line with traffic, and around the box it leads to. */
function useTraffic(id: string, traffic: TrafficData, path: string, into: Box | null): void {
  const { style } = useContext(LineStyleContext)
  const reference = useContext(TrafficReference)
  const own = traffic.isTrunk ? TRUNK_COLOR : traffic.vlan === null ? null : vlanColor(traffic.vlan)
  const streams = traffic.rates ? lineStreams({ rates: traffic.rates, color: own, reference }, style) : []
  useTrack(id, traffic.isActive ? { path, streams, into, isFaded: Boolean(traffic.isFaded) } : null)
}

export function TrafficEdge({ id, source, target, data, ...given }: EdgeProps) {
  const traffic = data as TrafficData
  const ends = useShortestEnds(source, target, given)
  const reference = useContext(TrafficReference)
  const box = useBox(target)
  // A bridge carries everything behind it and would light up all the time.
  const into = useInternalNode(target)?.type === 'bridge' ? null : box
  const [path] = getBezierPath(ends)
  useTraffic(id, traffic, path, into)
  const busiest = Math.max(traffic.rates?.download ?? 0, traffic.rates?.upload ?? 0)
  const isMoving = useIsMoving(traffic.isActive)
  const opacity = lineOpacity({ isVlan: traffic.vlan !== null, isActive: traffic.isActive, isMoving })
  const color = traffic.isTrunk ? TRUNK_COLOR : vlanColor(traffic.vlan)
  const label = labelSpot(ends)
  return (
    <>
      <g className={traffic.isFaded ? 'map-faded' : ''}>
        <BaseEdge path={path} style={{ stroke: color, strokeWidth: lineWidth(level(busiest, reference)), opacity }} />
      </g>
      <TrafficLabel traffic={traffic} x={label.x} y={label.y} />
    </>
  )
}
