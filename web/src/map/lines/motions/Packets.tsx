import { dotSeconds } from '../lineStrength'
import { direction, starts, type MotionProps } from './motion'

// Each direction keeps to its own side of the line.
const SIDE = { to: -7, back: 1 }

export function Packets({ path, streams }: MotionProps) {
  return streams.map((stream) =>
    starts(stream, 3).map((begin) => (
      <rect key={`${stream.isBack}${begin}`} x={-5} y={stream.isBack ? SIDE.back : SIDE.to} width={10} height={6} rx={2} fill={stream.color}>
        <animateMotion dur={`${dotSeconds(stream.bitsPerSecond)}s`} begin={`${begin}s`} repeatCount="indefinite" rotate="auto" path={path} {...direction(stream)} />
      </rect>
    )),
  )
}
