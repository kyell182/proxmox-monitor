import { carriers } from '../../lineStrength'
import { pointAt } from '../curve'
import { shares } from './phase'
import type { Painter } from './painter'

// Each direction keeps to its own side of the line.
const SIDE = { down: -7, up: 1 }
const SIZE = { width: 10, height: 6 }

export const packets: Painter = (brush, { curve, streams }, seconds) => {
  const { context } = brush
  for (const stream of streams) {
    context.fillStyle = brush.color(stream.color)
    for (const share of shares(stream, carriers(stream.level), seconds)) {
      const { x, y, angle } = pointAt(curve, share)
      context.save()
      context.translate(x, y)
      context.rotate(angle)
      context.fillRect(-SIZE.width / 2, stream.isBack ? SIDE.up : SIDE.down, SIZE.width, SIZE.height)
      context.restore()
    }
  }
}
