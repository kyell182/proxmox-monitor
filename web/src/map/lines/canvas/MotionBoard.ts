import { curveOf, type Curve } from './curve'
import type { Track } from './track'

export interface PlacedTrack extends Track {
  curve: Curve
}

/** Where the lines of a map tell what has to move on them, for the one drawing surface to read. */
export class MotionBoard {
  private readonly tracks = new Map<string, PlacedTrack>()

  set(id: string, track: Track): void {
    const known = this.tracks.get(id)
    // Working out the curve again is only needed when the line moved.
    const curve = known?.path === track.path ? known.curve : curveOf(track.path)
    this.tracks.set(id, { ...track, curve })
  }

  remove(id: string): void {
    this.tracks.delete(id)
  }

  all(): Iterable<PlacedTrack> {
    return this.tracks.values()
  }
}
