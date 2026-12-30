/** Something that travels one way over a line. */
export interface Stream {
  color: string
  bitsPerSecond: number
  /** From 0 for calm to 1 for as busy as the busiest of the map. */
  level: number
  /** Runs from the end of the line to its start: an upload. */
  isBack: boolean
}

/** A stream as it is drawn now. */
export interface MovingStream extends Stream {
  /** How many times something has gone the whole line since it appeared, with the part of the way it is on. */
  trips: number
}
