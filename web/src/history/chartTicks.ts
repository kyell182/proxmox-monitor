import { GRID_FRACTIONS } from './chartGeometry'
import type { Timeframe } from './history'

export interface TimeTick {
  /** Place on the time axis, 0 = oldest, 1 = now. */
  fraction: number
  label: string
}

const LOCALE = 'nl-NL'

const TICK_FORMATS: Record<Timeframe, Intl.DateTimeFormatOptions> = {
  hour: { hour: '2-digit', minute: '2-digit' },
  day: { hour: '2-digit', minute: '2-digit' },
  week: { weekday: 'short', day: 'numeric' },
  month: { day: 'numeric', month: 'short' },
  year: { month: 'short', year: '2-digit' },
}

const FULL_FORMAT: Intl.DateTimeFormatOptions = { weekday: 'short', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }

export function formatMoment(seconds: number): string {
  return new Intl.DateTimeFormat(LOCALE, FULL_FORMAT).format(new Date(seconds * 1000))
}

export function timeTicks(start: number, end: number, timeframe: Timeframe): TimeTick[] {
  const format = new Intl.DateTimeFormat(LOCALE, TICK_FORMATS[timeframe])
  return GRID_FRACTIONS.map((fraction) => ({
    fraction,
    label: format.format(new Date((start + fraction * (end - start)) * 1000)),
  }))
}
