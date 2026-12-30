// The line style with a glowing line and dashes.

import { lineWidth } from '../../lineStrength'
import type { Painter } from './painter'

const DASH = 14
const GAP = 30
const GLOW_OPACITY = 0.14
/** Dashes move this many times as fast as a dot crosses the line. */
const PACE = 4

/** The whole line glows and streams, each direction its own way. */
export const tube: Painter = (brush, { path, streams }) => {
  const { context } = brush
  const line = new Path2D(path)
  context.lineCap = 'round'
  for (const stream of streams) {
    context.strokeStyle = brush.color(stream.color)
    // A wide faint line instead of a blur, which a tv draws too slowly.
    context.globalAlpha = brush.opacity * GLOW_OPACITY
    context.lineWidth = lineWidth(stream.level) * 3
    context.setLineDash([])
    context.stroke(line)
    context.globalAlpha = brush.opacity
    context.lineWidth = lineWidth(stream.level) + 1
    context.setLineDash([DASH, GAP])
    context.lineDashOffset = (stream.isBack ? 1 : -1) * stream.trips * PACE * (DASH + GAP)
    context.stroke(line)
  }
  context.setLineDash([])
}
