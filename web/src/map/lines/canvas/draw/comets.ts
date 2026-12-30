import { carriers, lineWidth } from '../../lineStrength'
import { lengthOf, pointAt, type Curve } from '../curve'
import { shares } from './phase'
import type { Painter } from './painter'

// The tail stretches with the traffic, in pixels of the map.
const TAIL = { calm: 22, busy: 68 }
const TAIL_POINTS = 10
/** Laid over each other: a long faint tail with a short bright one in front. */
const LAYERS = [{ length: 1, width: 0.8, opacity: 0.35 }, { length: 0.45, width: 1, opacity: 0.8 }]
const HALO = { reach: 1.8, opacity: 0.18 }
/** Each direction keeps to its own side of the line, this share of a head away from the middle. */
const LANE = 0.9

interface Comet {
  curve: Curve
  share: number
  /** +1 when the tail lies further along the line, as it does for an upload. */
  behind: 1 | -1
  radius: number
  /** How far beside the line it travels. */
  aside: number
}

const within = (share: number) => Math.min(1, Math.max(0, share))

/** The place `extra` pixels further aside than the lane of the comet, at a share of the way. */
function beside({ curve, aside }: Comet, share: number, extra = 0): [number, number] {
  const { x, y, angle } = pointAt(curve, share)
  const away = aside + extra
  return [x - Math.sin(angle) * away, y + Math.cos(angle) * away]
}

/** A tail that follows the bend of the line and narrows to a point. */
function tail(context: CanvasRenderingContext2D, comet: Comet, length: number): void {
  const { curve, share, behind, radius } = comet
  const reach = length / (lengthOf(curve) || 1)
  const sides = Array.from({ length: TAIL_POINTS }, (_, index) => {
    const along = index / (TAIL_POINTS - 1)
    const at = within(share + behind * reach * along)
    const half = radius * (1 - along)
    return { left: beside(comet, at, half), right: beside(comet, at, -half) }
  })
  context.beginPath()
  for (const { left } of sides) context.lineTo(...left)
  for (const { right } of sides.reverse()) context.lineTo(...right)
  context.fill()
}

function head(context: CanvasRenderingContext2D, comet: Comet, opacity: number): void {
  const { radius } = comet
  const [x, y] = beside(comet, comet.share)
  // A faint disc instead of a blur, which a tv draws too slowly.
  for (const [size, alpha] of [[radius * HALO.reach, HALO.opacity], [radius, 1]]) {
    context.globalAlpha = opacity * alpha
    context.beginPath()
    context.arc(x, y, size, 0, 2 * Math.PI)
    context.fill()
  }
}

/** A bright head with a tail that thins and fades behind it. */
export const comets: Painter = (brush, { curve, streams }) => {
  const { context } = brush
  for (const stream of streams) {
    context.fillStyle = brush.color(stream.color)
    const radius = lineWidth(stream.level) / 2 + 2
    const length = TAIL.calm + stream.level * (TAIL.busy - TAIL.calm)
    const behind = stream.isBack ? 1 : -1
    for (const share of shares(stream, carriers(stream.level))) {
      const comet: Comet = { curve, share, behind, radius, aside: behind * radius * LANE }
      for (const layer of LAYERS) {
        context.globalAlpha = brush.opacity * layer.opacity
        tail(context, { ...comet, radius: radius * layer.width }, length * layer.length)
      }
      head(context, comet, brush.opacity)
    }
  }
}
