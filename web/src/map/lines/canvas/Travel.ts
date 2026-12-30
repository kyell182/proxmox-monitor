import { dotSeconds } from '../lineStrength'
import type { MovingStream, Stream } from '../motions/motion'

/** Seconds in which a line takes on most of a change in traffic. */
const EASE_SECONDS = 0.6

interface Reached {
  trips: number
  level: number
  at: number
}

/**
 * How far everything on the lines has come. Added up picture by picture: worked out from the clock and the
 * speed of now, a little more or less traffic would put every dot somewhere else.
 */
export class Travel {
  private readonly reached = new Map<string, Reached>()

  move(key: string, stream: Stream, seconds: number): MovingStream {
    const known = this.reached.get(key)
    const passed = known ? seconds - known.at : 0
    // Speed and width grow towards the new figures instead of jumping there.
    const level = known ? known.level + (stream.level - known.level) * (1 - Math.exp(-passed / EASE_SECONDS)) : stream.level
    const trips = known ? known.trips + passed / dotSeconds(level) : 0
    this.reached.set(key, { trips, level, at: seconds })
    return { ...stream, level, trips }
  }

  forget(key: string): void {
    this.reached.delete(key)
  }
}
