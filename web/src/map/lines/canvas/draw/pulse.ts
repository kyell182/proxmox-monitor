// The line style with waves.

import { carriers, lineWidth } from '../../lineStrength'
import { lengthOf } from '../curve'
import { shares } from './phase'
import type { Painter } from './painter'

const WAVE_SHARE = 0.1

/** Short waves that shoot through the line. */
export const pulse: Painter = (brush, { curve, path, streams }) => {
  const { context } = brush
  const line = new Path2D(path)
  const length = lengthOf(curve)
  const wave = length * WAVE_SHARE
  context.lineCap = 'round'
  for (const stream of streams) {
    context.strokeStyle = brush.color(stream.color)
    context.lineWidth = lineWidth(stream.level) + 2
    // One dash and a gap longer than the line, shifted to where the wave is.
    context.setLineDash([wave, length * 2])
    for (const share of shares(stream, carriers(stream.level))) {
      context.lineDashOffset = wave / 2 - share * length
      context.stroke(line)
    }
  }
  context.setLineDash([])
}
