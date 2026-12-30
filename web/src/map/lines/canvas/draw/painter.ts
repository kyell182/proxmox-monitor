// What every line style gets to draw with.

import type { MovingTrack } from '../MotionBoard'

export interface Brush {
  context: CanvasRenderingContext2D
  /** Turns a colour of the theme, such as `var(--accent)`, into one a canvas knows. */
  color: (wanted: string) => string
  /** Of the line being drawn: less when it is faded. */
  opacity: number
}

/** Draws the movement of one line as far as it has come. */
export type Painter = (brush: Brush, track: MovingTrack) => void
