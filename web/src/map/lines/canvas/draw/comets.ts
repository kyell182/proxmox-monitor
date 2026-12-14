import { carriers } from '../../lineStrength'
import { lengthOf, pointAt } from '../curve'
import { shares } from './phase'
import type { Painter } from './painter'

const HEAD_WIDTH = 8
const TAIL_PIXELS = 34
const TAIL_PARTS = 3

/** A head with a tail that thins and fades behind it. */
export const comets: Painter = (brush, { curve, streams }, seconds) => {
  const { context } = brush
  context.lineCap = 'round'
  const tail = TAIL_PIXELS / (lengthOf(curve) || 1)
  for (const stream of streams) {
    context.strokeStyle = brush.color(stream.color)
    for (const share of shares(stream, carriers(stream.level), seconds)) {
      for (let part = 0; part < TAIL_PARTS; part++) {
        const back = (from: number) => Math.min(1, Math.max(0, share + (stream.isBack ? from : -from)))
        const [start, end] = [pointAt(curve, back((tail * part) / TAIL_PARTS)), pointAt(curve, back((tail * (part + 1)) / TAIL_PARTS))]
        context.globalAlpha = brush.opacity * (1 - part / TAIL_PARTS)
        context.lineWidth = HEAD_WIDTH * (1 - part / (TAIL_PARTS + 1))
        context.beginPath()
        context.moveTo(start.x, start.y)
        context.lineTo(end.x, end.y)
        context.stroke()
      }
    }
  }
}
