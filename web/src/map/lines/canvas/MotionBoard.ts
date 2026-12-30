// The lines that have something moving on them.

import type { MovingStream } from '../motions/motion'
import { curveOf, type Curve } from './curve'
import type { Track } from './track'
import { Travel } from './Travel'

export interface PlacedTrack extends Track {
  curve: Curve
}

export interface MovingTrack extends PlacedTrack {
  streams: MovingStream[]
}

const keyOf = (id: string, isBack: boolean) => `${id}:${isBack ? 'back' : 'to'}`

/** Where the lines of a map tell what has to move on them, for the one drawing surface to read. */
export class MotionBoard {
  private readonly tracks = new Map<string, PlacedTrack>()
  private readonly travel = new Travel()

  set(id: string, track: Track): void {
    const known = this.tracks.get(id)
    // Working out the curve again is only needed when the line moved.
    const curve = known?.path === track.path ? known.curve : curveOf(track.path)
    this.tracks.set(id, { ...track, curve })
  }

  remove(id: string): void {
    this.tracks.delete(id)
    this.travel.forget(keyOf(id, false))
    this.travel.forget(keyOf(id, true))
  }

  /** Every line with what is on it, moved on to this moment. */
  moved(seconds: number): MovingTrack[] {
    return Array.from(this.tracks, ([id, track]) => ({
      ...track,
      streams: track.streams.map((stream) => this.travel.move(keyOf(id, stream.isBack), stream, seconds)),
    }))
  }
}
