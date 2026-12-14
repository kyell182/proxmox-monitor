import { carriers, dotSeconds } from '../lineStrength'
import { direction, starts, type MotionProps, type Stream } from './motion'

const TAIL = Array.from({ length: 8 }, (_, step) => step)
const HEAD_RADIUS = 4
const STEP_SECONDS = 0.025

function Comet({ path, stream, begin }: { path: string; stream: Stream; begin: number }) {
  const seconds = dotSeconds(stream.bitsPerSecond)
  return TAIL.map((step) => (
    <circle key={step} r={HEAD_RADIUS - step * 0.4} fill={stream.color} opacity={1 - step / TAIL.length}>
      {/* Every part of the tail starts a moment later, so it trails the head. */}
      <animateMotion dur={`${seconds}s`} begin={`${begin + step * STEP_SECONDS - seconds}s`} repeatCount="indefinite" path={path} {...direction(stream)} />
    </circle>
  ))
}

export function Comets({ path, streams }: MotionProps) {
  return streams.map((stream) => starts(stream, carriers(stream.bitsPerSecond)).map((begin) => <Comet key={`${stream.isBack}${begin}`} path={path} stream={stream} begin={begin} />))
}
