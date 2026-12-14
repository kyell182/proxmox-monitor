import { BaseEdge, EdgeLabelRenderer, type EdgeProps } from '@xyflow/react'
import { useContext } from 'react'
import { formatRate } from '../../shared/formatFigures'
import type { TrafficData } from '../mapTypes'
import { lineWidth } from './lineStrength'
import { LineMotion } from './motions/LineMotion'
import { LineStyleContext } from './style/LineStyleContext'

const BULGE = 60
const BULGE_PER_PIXEL = 0.25
const COLOR = 'var(--flow-alt)'

/** A bow to the right between two guests that talk to each other; further apart bows wider. */
export function FlowEdge({ sourceX, sourceY, targetX, targetY, data }: EdgeProps) {
  const flow = data as TrafficData
  const { style } = useContext(LineStyleContext)
  const bits = flow.bitsPerSecond ?? 0
  const reach = BULGE + Math.abs(targetY - sourceY) * BULGE_PER_PIXEL
  const controlX = Math.max(sourceX, targetX) + reach
  const path = `M ${sourceX},${sourceY} C ${controlX},${sourceY} ${controlX},${targetY} ${targetX},${targetY}`
  // Three quarters of the control distance is where this curve reaches furthest.
  const labelX = Math.max(sourceX, targetX) + reach * 0.75
  return (
    <>
      <g className={flow.isFaded ? 'map-faded' : ''}>
        <BaseEdge path={path} style={{ stroke: COLOR, strokeWidth: lineWidth(bits), opacity: 0.6, fill: 'none' }} />
        {flow.isActive && <LineMotion motion={style.motion} path={path} streams={[{ color: COLOR, bitsPerSecond: bits, isBack: false }]} />}
      </g>
      <EdgeLabelRenderer>
        <div className={`map-edge__label map-edge__label--flow nodrag nopan ${flow.isFaded ? 'map-faded' : ''}`} style={{ transform: `translate(-50%, -50%) translate(${labelX}px, ${(sourceY + targetY) / 2}px)` }}>
          ↔ {formatRate(bits)}
        </div>
      </EdgeLabelRenderer>
    </>
  )
}
