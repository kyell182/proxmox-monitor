/** Something that travels one way over a line. */
export interface Stream {
  color: string
  bitsPerSecond: number
  /** From 0 for calm to 1 for as busy as the busiest of the map. */
  level: number
  /** Runs from the end of the line to its start: an upload. */
  isBack: boolean
}
