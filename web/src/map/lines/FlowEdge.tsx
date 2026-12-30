// The line between two guests that talk to each other.

import { BaseEdge, EdgeLabelRenderer, type EdgeProps } from '@xyflow/react'
import { useContext } from 'react'
import { useIsMoving } from './canvas/useIsMoving'
import { useTrack } from './canvas/useTrack'
import { formatRate } from '../../shared/formatFigures'
import type { TrafficData } from '../mapTypes'
import { level, lineOpacity, lineWidth } from './lineStrength'
import { TrafficReference } from './TrafficReference'

const BULGE = 60
const BULGE_PER_PIXEL = 0.25
const COLOR = 'var(--flow-alt)'

/** A bow to the right between two guests that talk to each other; further apart bows wider. */
export function FlowEdge({ id, sourceX, sourceY, targetX, targetY, data }: EdgeProps) {
  const flow = data as TrafficData
  const bits = flow.bitsPerSecond ?? 0
  const isMoving = useIsMoving(flow.isActive)
  const busy = level(bits, useContext(TrafficReference))
  const reach = BULGE + Math.abs(targetY - sourceY) * BULGE_PER_PIXEL
  const controlX = Math.max(sourceX, targetX) + reach
  const path = `M ${sourceX},${sourceY} C ${controlX},${sourceY} ${controlX},${targetY} ${targetX},${targetY}`
  // Three quarters of the control distance is where this curve reaches furthest.
  const labelX = Math.max(sourceX, targetX) + reach * 0.75
  const streams = [{ color: COLOR, bitsPerSecond: bits, level: busy, isBack: false }]
  useTrack(id, flow.isActive ? { path, streams, into: null, isFaded: Boolean(flow.isFaded) } : null)
  return (
    <>
      <g className={flow.isFaded ? 'map-faded' : ''}>
        <BaseEdge path={path} style={{ stroke: COLOR, strokeWidth: lineWidth(busy), opacity: lineOpacity({ isVlan: false, isActive: flow.isActive, isMoving }), fill: 'none' }} />
      </g>
      <EdgeLabelRenderer>
        <div className={`map-edge__label map-edge__label--flow nodrag nopan ${flow.isFaded ? 'map-faded' : ''}`} style={{ transform: `translate(-50%, -50%) translate(${labelX}px, ${(sourceY + targetY) / 2}px)` }}>
          ↔ {formatRate(bits)}
        </div>
      </EdgeLabelRenderer>
    </>
  )
}
