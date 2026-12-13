import type { Selection } from './useDrag'

/** Fingers closer together than this cannot say how far to zoom. */
const CLOSEST = 0.05

/** Where two fingers are across a chart, from 0 to 1. */
export type Fingers = [number, number]

/**
 * The stretch of the current view that should fill the chart, so that what was under each
 * finger stays under it. Spreading gives less than the view (below 0 or above 1: more).
 */
export function pinchView([firstStart, secondStart]: Fingers, [first, second]: Fingers): Selection | null {
  if (Math.abs(secondStart - firstStart) < CLOSEST || Math.abs(second - first) < CLOSEST) return null
  const scale = (secondStart - firstStart) / (second - first)
  if (scale <= 0) return null
  const from = firstStart - scale * first
  return { from, to: from + scale }
}
