import type { ChartRange } from '../chart/chartGeometry'
import { TIMEFRAMES, type LinePoint, type Timeframe } from '../history'

/** A fixed period up to now, or one with its own begin and end. */
export type Choice = { preset: Timeframe } | { custom: ChartRange }

/** The period on screen, and which of Proxmox' series covers it. */
export interface Shown {
  range: ChartRange
  timeframe: Timeframe
  name: string
}

export const SECONDS_PER_HOUR = 3600
/** Proxmox has a point per minute at best, so a narrower period would be empty. */
export const MIN_SPAN_SECONDS = 600

const reach = (timeframe: (typeof TIMEFRAMES)[number]) => timeframe.hours * SECONDS_PER_HOUR

/** The finest series that still goes back to the start. */
export function timeframeFor(start: number, now: number): Timeframe {
  return (TIMEFRAMES.find((timeframe) => now - start <= reach(timeframe)) ?? TIMEFRAMES[TIMEFRAMES.length - 1]).value
}

export function resolve(choice: Choice, now: number): Shown {
  if ('custom' in choice) {
    return { range: choice.custom, timeframe: timeframeFor(choice.custom.start, now), name: 'eigen periode' }
  }
  const timeframe = TIMEFRAMES.find((item) => item.value === choice.preset)!
  return { range: { start: now - reach(timeframe), end: now }, timeframe: timeframe.value, name: `laatste ${timeframe.label.toLowerCase()}` }
}

/** Why this period cannot be shown, or null when it can. */
export function refusal({ start, end }: ChartRange, now: number): string | null {
  if (!Number.isFinite(start) || !Number.isFinite(end)) return 'Vul een begin en een einde in.'
  if (end <= start) return 'Het einde moet na het begin komen.'
  if (start >= now) return 'Het begin ligt in de toekomst.'
  if (now - start > reach(TIMEFRAMES[TIMEFRAMES.length - 1])) return 'Proxmox bewaart niet langer dan een jaar.'
  return null
}

/** A dragged stretch, widened around its middle when it is too narrow to show anything. */
export function zoomRange(start: number, end: number): ChartRange {
  const missing = Math.max(0, MIN_SPAN_SECONDS - (end - start))
  return { start: Math.round(start - missing / 2), end: Math.round(end + missing / 2) }
}

/** Twice as wide around the same middle, never past now or further back than Proxmox keeps. Null when already at that. */
export function zoomOut({ start, end }: ChartRange, now: number): ChartRange | null {
  const longest = reach(TIMEFRAMES[TIMEFRAMES.length - 1])
  if (start <= now - longest) return null
  const span = Math.min((end - start) * 2, longest)
  const wideEnd = Math.min(now, Math.round((start + end + span) / 2))
  const wideStart = Math.max(wideEnd - span, now - longest)
  return { start: wideStart, end: wideStart + span }
}

export function within<Point extends { time: number }>(points: Point[], range: ChartRange): Point[] {
  return points.filter((point) => point.time >= range.start && point.time <= range.end)
}

export function linesWithin(lines: Record<string, LinePoint[]>, range: ChartRange): Record<string, LinePoint[]> {
  return Object.fromEntries(Object.entries(lines).map(([id, points]) => [id, within(points, range)]))
}

/** How far apart the measurements are, in words, or null when there are too few to tell. */
export function describeStep(points: { time: number }[]): string | null {
  if (points.length < 3) return null
  const minutes = Math.round(Math.min(...points.slice(1).map((point, index) => point.time - points[index].time)) / 60)
  if (minutes < 1) return null
  if (minutes < 60) return minutes === 1 ? 'een meetpunt per minuut' : `een meetpunt per ${minutes} minuten`
  if (minutes < 60 * 24) return `een meetpunt per ${Math.round(minutes / 60)} uur`
  return `een meetpunt per ${Math.round(minutes / 60 / 24)} dagen`
}
