import { pingSeconds } from '../../lineStrength'
import type { Stream } from '../../motions/motion'
import type { Box } from '../../shortestEnds'
import type { Brush } from './painter'

const CORNER = 14
/** How long one ping is visible. */
const PING_SECONDS = 0.7
const PING_WIDTH = 3
const STEADY_WIDTH = 4

function ring({ context }: Brush, box: Box, reach: number): void {
  const [left, top, right, bottom] = [box.x - reach, box.y - reach, box.x + box.width + reach, box.y + box.height + reach]
  const corner = CORNER + reach
  context.beginPath()
  context.moveTo(left + corner, top)
  context.arcTo(right, top, right, bottom, corner)
  context.arcTo(right, bottom, left, bottom, corner)
  context.arcTo(left, bottom, left, top, corner)
  context.arcTo(left, top, right, top, corner)
  context.stroke()
}

/** Stays lit: this much traffic is not a matter of now and then. */
function steady(brush: Brush, box: Box, stream: Stream): void {
  brush.context.globalAlpha = brush.opacity * 0.9
  brush.context.lineWidth = STEADY_WIDTH
  // Upload outside download, so both show when both are heavy.
  ring(brush, box, stream.isBack ? STEADY_WIDTH + 2 : STEADY_WIDTH / 2)
}

/** A download falls onto the box, an upload leaves it. */
function ping(brush: Brush, box: Box, stream: Stream, seconds: number): void {
  const passed = (seconds % pingSeconds(stream.level)) / PING_SECONDS
  if (passed >= 1) return
  const reach = 5 + stream.level * 8
  brush.context.globalAlpha = brush.opacity * (0.45 + stream.level * 0.5) * (1 - passed)
  brush.context.lineWidth = PING_WIDTH
  ring(brush, box, reach * (stream.isBack ? passed : 1 - passed))
}

/** The rings around a box, one for each direction. From `steadyFrom` bits per second a ring stays; 0 never. */
export function rings(brush: Brush, box: Box, streams: Stream[], seconds: number, steadyFrom: number): void {
  for (const stream of streams) {
    brush.context.strokeStyle = brush.color(stream.color)
    if (steadyFrom > 0 && stream.bitsPerSecond >= steadyFrom) steady(brush, box, stream)
    else ping(brush, box, stream, seconds)
  }
}
