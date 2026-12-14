import type { Stream } from '../motions/motion'
import type { Box } from '../shortestEnds'

/** Everything that moves for one line of the map. */
export interface Track {
  path: string
  streams: Stream[]
  /** The box the line leads to, when it may ping. */
  into: Box | null
  isFaded: boolean
}
