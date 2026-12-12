import { BaseEdge, EdgeLabelRenderer, type EdgeProps } from '@xyflow/react'
import { formatRate } from '../../shared/formatFigures'
import type { TrafficData } from '../mapTypes'

const BULGE = 60
const BULGE_PER_PIXEL = 0.25

/** A bow to the right between two guests that talk to each other; further apart bows wider. */
export function FlowEdge({ sourceX, sourceY, targetX, targetY, data }: EdgeProps) {
  const flow = data as TrafficData
  const reach = BULGE + Math.abs(targetY - sourceY) * BULGE_PER_PIXEL
  const controlX = Math.max(sourceX, targetX) + reach
  const path = `M ${sourceX},${sourceY} C ${controlX},${sourceY} ${controlX},${targetY} ${targetX},${targetY}`
  // Three quarters of the control distance is where this curve reaches furthest.
  const labelX = Math.max(sourceX, targetX) + reach * 0.75
  return (
    <>
      <BaseEdge path={path} style={{ stroke: 'var(--flow-alt)', strokeWidth: 2.5, fill: 'none' }} className="map-edge--flowing" />
      <EdgeLabelRenderer>
        <div className="map-edge__label map-edge__label--flow nodrag nopan" style={{ transform: `translate(-50%, -50%) translate(${labelX}px, ${(sourceY + targetY) / 2}px)` }}>
          ↔ {formatRate(flow.bitsPerSecond ?? 0)}
        </div>
      </EdgeLabelRenderer>
    </>
  )
}
