import { dotSeconds } from '../lineStrength'

/** Something that travels one way over a line. */
export interface Stream {
  color: string
  bitsPerSecond: number
  /** Runs from the end of the line to its start. */
  isBack: boolean
}

export interface MotionProps {
  path: string
  streams: Stream[]
}

/** The attributes that make `animateMotion` run a line in the direction of a stream. */
export const direction = ({ isBack }: Stream) => (isBack ? { keyPoints: '1;0', keyTimes: '0;1', calcMode: 'linear' } : {})

/** One moment for each of `count` things that follow each other on a line. */
export function starts(stream: Stream, count: number): number[] {
  const seconds = dotSeconds(stream.bitsPerSecond)
  return Array.from({ length: count }, (_, index) => -(index * seconds) / count)
}
