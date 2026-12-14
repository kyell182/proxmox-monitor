import { pingSeconds, pingStrength } from '../lineStrength'
import type { Box } from '../shortestEnds'

const CORNER = 14
/** How long one ping is visible. */
const PING_SECONDS = 0.7

/** A ring that leaves a box as something arrives: the busier the line, the more often and the brighter. */
export function ArrivalGlow({ box, color, bitsPerSecond }: { box: Box; color: string; bitsPerSecond: number }) {
  const seconds = pingSeconds(bitsPerSecond)
  const strength = pingStrength(bitsPerSecond)
  const reach = 5 + strength * 7
  const shown = Math.min(0.9, PING_SECONDS / seconds)
  const grows = (from: number, by: number) => `${from};${from + by};${from + by}`
  const timing = { keyTimes: `0;${shown};1`, dur: `${seconds}s`, repeatCount: 'indefinite' }
  return (
    <rect x={box.x} y={box.y} width={box.width} height={box.height} rx={CORNER} fill="none" stroke={color} strokeWidth={3} opacity={0}>
      <animate attributeName="opacity" values={`${0.45 + strength * 0.5};0;0`} {...timing} />
      <animate attributeName="x" values={grows(box.x, -reach)} {...timing} />
      <animate attributeName="y" values={grows(box.y, -reach)} {...timing} />
      <animate attributeName="width" values={grows(box.width, 2 * reach)} {...timing} />
      <animate attributeName="height" values={grows(box.height, 2 * reach)} {...timing} />
    </rect>
  )
}
