import type { CSSProperties } from 'react'
import type { Sample } from './chartGeometry'

/** One line as it is drawn. */
export interface ChartLine {
  key: string
  name: string
  /** Which colour, from 0 on. It stays with the line while it is chosen. */
  slot: number
  isDashed: boolean
  samples: Sample[]
  /** What the subject was given, for amounts next to percentages. */
  bytes?: number
  /** Such as "2 cores". */
  units?: string
  /** Set when the line is drawn as a part of the whole location. */
  share?: number
}

export function lineClass(base: string, line: Pick<ChartLine, 'slot' | 'isDashed'>): string {
  return `${base} series-${line.slot}${line.isDashed ? ' series--dashed' : ''}`
}

/** The colours of theme.css that were chosen to be told apart; after these they are made up. */
const FIXED_COLOURS = 8
/** Steps round the colour wheel by this angle never land on a hue they used before. */
const GOLDEN_ANGLE = 137.508

/** The colour of a line beyond the fixed ones, as a style next to its `lineClass`. */
export function seriesStyle(slot: number): CSSProperties | undefined {
  if (slot < FIXED_COLOURS) return undefined
  const hue = ((slot - FIXED_COLOURS + 1) * GOLDEN_ANGLE) % 360
  return { '--series': `oklch(var(--series-lightness) 0.14 ${hue.toFixed(1)}deg)` } as CSSProperties
}
