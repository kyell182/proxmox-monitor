import type { PlacedTrack } from '../MotionBoard'

export interface Brush {
  context: CanvasRenderingContext2D
  /** Turns a colour of the theme, such as `var(--accent)`, into one a canvas knows. */
  color: (wanted: string) => string
  /** Of the line being drawn: less when it is faded. */
  opacity: number
}

/** Draws the movement of one line at a moment in time. */
export type Painter = (brush: Brush, track: PlacedTrack, seconds: number) => void
