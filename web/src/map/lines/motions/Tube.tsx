import { dotSeconds, lineWidth } from '../lineStrength'
import type { MotionProps } from './motion'

const DASH = 18
const GAP = 14

/** The whole line glows and streams towards the machine. */
export function Tube({ path, streams }: MotionProps) {
  const bits = streams.reduce((sum, stream) => sum + stream.bitsPerSecond, 0)
  const width = lineWidth(bits)
  const color = streams[0]?.color
  return (
    <>
      {/* A wide faint line instead of a blur, which a tv draws too slowly. */}
      <path d={path} fill="none" stroke={color} strokeWidth={width * 4} strokeLinecap="round" opacity={0.18} />
      <path d={path} fill="none" stroke={color} strokeWidth={width + 1} strokeLinecap="round" strokeDasharray={`${DASH} ${GAP}`}>
        <animate attributeName="stroke-dashoffset" from={DASH + GAP} to={0} dur={`${dotSeconds(bits) / 4}s`} repeatCount="indefinite" />
      </path>
    </>
  )
}
