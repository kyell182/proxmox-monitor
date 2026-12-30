// The labels along the time axis.

import { GRID_FRACTIONS } from './chartGeometry'

export interface TimeTick {
  /** Place on the time axis, 0 = oldest, 1 = newest. */
  fraction: number
  label: string
}

const LOCALE = 'nl-NL'
const SECONDS_PER_DAY = 24 * 3600

/** The longer the period, the coarser the labels: the first whose span is long enough. */
const TICK_FORMATS: { upToDays: number; format: Intl.DateTimeFormatOptions }[] = [
  { upToDays: 1.1, format: { hour: '2-digit', minute: '2-digit' } },
  { upToDays: 3, format: { weekday: 'short', hour: '2-digit', minute: '2-digit' } },
  { upToDays: 14, format: { weekday: 'short', day: 'numeric' } },
  { upToDays: 120, format: { day: 'numeric', month: 'short' } },
  { upToDays: Infinity, format: { month: 'short', year: '2-digit' } },
]

const FULL_FORMAT: Intl.DateTimeFormatOptions = { weekday: 'short', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }

export function formatMoment(seconds: number): string {
  return new Intl.DateTimeFormat(LOCALE, FULL_FORMAT).format(new Date(seconds * 1000))
}

export function timeTicks(start: number, end: number): TimeTick[] {
  const days = (end - start) / SECONDS_PER_DAY
  const format = new Intl.DateTimeFormat(LOCALE, TICK_FORMATS.find((item) => days <= item.upToDays)!.format)
  return GRID_FRACTIONS.map((fraction) => ({
    fraction,
    label: format.format(new Date((start + fraction * (end - start)) * 1000)),
  }))
}
