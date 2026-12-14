import { dotSeconds, lineWidth } from '../lineStrength'
import type { MotionProps } from './motion'

const PARTS = [0, 0.5]

/** Dots that travel along a line while there is traffic on it: one figure for both directions. */
export function Dots({ path, streams }: MotionProps) {
  const bits = streams.reduce((sum, stream) => sum + stream.bitsPerSecond, 0)
  const seconds = dotSeconds(bits)
  return (
    <>
      {PARTS.map((part) => (
        <circle key={part} r={lineWidth(bits) / 2 + 1.5} fill={streams[0]?.color}>
          <animateMotion dur={`${seconds}s`} begin={`-${part * seconds}s`} repeatCount="indefinite" path={path} />
        </circle>
      ))}
    </>
  )
}
