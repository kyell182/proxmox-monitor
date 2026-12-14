import { dotSeconds, lineWidth } from '../lineStrength'
import type { MotionProps } from './motion'

// Measured in hundredths of the line, whatever its length.
const WAVE = 14

export function Pulse({ path, streams }: MotionProps) {
  return streams.map((stream) => (
    <path key={String(stream.isBack)} d={path} pathLength={100} fill="none" stroke={stream.color} strokeLinecap="round"
      strokeWidth={lineWidth(stream.bitsPerSecond) + 2} strokeDasharray={`${WAVE} 200`}>
      <animate attributeName="stroke-dashoffset" from={stream.isBack ? -100 : WAVE} to={stream.isBack ? WAVE : -100}
        dur={`${dotSeconds(stream.bitsPerSecond)}s`} repeatCount="indefinite" />
    </path>
  ))
}
