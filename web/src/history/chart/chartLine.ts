import type { Sample } from './chartGeometry'

/** One line as it is drawn. */
export interface ChartLine {
  key: string
  name: string
  /** Which of the fixed colours, 0 to 5. It stays with the line while it is chosen. */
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
