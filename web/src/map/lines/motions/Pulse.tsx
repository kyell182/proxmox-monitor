import { carriers, dotSeconds, lineWidth } from '../lineStrength'
import { starts, type MotionProps, type Stream } from './motion'

// Measured in hundredths of the line, whatever its length.
const WAVE = 10

function Wave({ path, stream, begin }: { path: string; stream: Stream; begin: number }) {
  return (
    <path d={path} pathLength={100} fill="none" stroke={stream.color} strokeLinecap="round"
      strokeWidth={lineWidth(stream.bitsPerSecond) + 2} strokeDasharray={`${WAVE} 200`}>
      <animate attributeName="stroke-dashoffset" from={stream.isBack ? -100 : WAVE} to={stream.isBack ? WAVE : -100}
        dur={`${dotSeconds(stream.bitsPerSecond)}s`} begin={`${begin}s`} repeatCount="indefinite" />
    </path>
  )
}

export function Pulse({ path, streams }: MotionProps) {
  return streams.map((stream) =>
    starts(stream, carriers(stream.bitsPerSecond)).map((begin) => <Wave key={`${stream.isBack}${begin}`} path={path} stream={stream} begin={begin} />),
  )
}
