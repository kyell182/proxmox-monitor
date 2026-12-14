import { carriers, dotSeconds, lineWidth } from '../lineStrength'
import { starts, type MotionProps } from './motion'

/** Dots that travel along a line while there is traffic on it: one figure for both directions. */
export function Dots({ path, streams }: MotionProps) {
  const bits = streams.reduce((sum, stream) => sum + stream.bitsPerSecond, 0)
  return starts({ color: '', isBack: false, bitsPerSecond: bits }, carriers(bits)).map((begin) => (
    <circle key={begin} r={lineWidth(bits) / 2 + 1.5} fill={streams[0]?.color}>
      <animateMotion dur={`${dotSeconds(bits)}s`} begin={`${begin}s`} repeatCount="indefinite" path={path} />
    </circle>
  ))
}
