// The line style with round dots.

import { carriers, lineWidth } from '../../lineStrength'
import { pointAt } from '../curve'
import { shares } from './phase'
import type { Painter } from './painter'

export const dots: Painter = (brush, { curve, streams }) => {
  for (const stream of streams) {
    brush.context.fillStyle = brush.color(stream.color)
    for (const share of shares(stream, carriers(stream.level))) {
      const { x, y } = pointAt(curve, share)
      brush.context.beginPath()
      brush.context.arc(x, y, lineWidth(stream.level) / 2 + 1.5, 0, 2 * Math.PI)
      brush.context.fill()
    }
  }
}
