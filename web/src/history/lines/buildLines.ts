// From measurements to the lines of the graph.

import type { ChartLine } from '../chart/chartLine'
import type { HistoryPoint, LinePoint } from '../history'
import type { Metric, Quantity } from '../metrics'
import { EXTRA, TOTAL, type Subject } from './subjects'

export interface Measurements {
  totals: HistoryPoint[]
  lines: Record<string, LinePoint[]>
}

type Point = { time: number } & Partial<Record<Quantity, number | null>>

function samplesOf(points: Point[], quantity: Quantity, factor: number) {
  return points.flatMap((point) => {
    const value = point[quantity]
    return value == null ? [] : [{ time: point.time, value: value * factor }]
  })
}

function quantitiesOf(subject: Subject, metric: Metric) {
  if (subject.id === EXTRA && metric.extra) return [{ key: metric.extra.quantity, label: '' }]
  return metric.quantities
}

function linesOfSubject(subject: Subject, slot: number, metric: Metric, measured: Measurements, isShared: boolean): ChartLine[] {
  const share = isShared ? subject.share : undefined
  const isWhole = subject.id === TOTAL || subject.id === EXTRA
  const points: Point[] = isWhole ? measured.totals : (measured.lines[subject.id] ?? [])
  const quantities = quantitiesOf(subject, metric)
  return quantities.map((quantity, index) => ({
    key: `${subject.id}:${quantity.key}`,
    name: quantities.length > 1 ? `${subject.label} ${quantity.label}` : subject.label,
    slot,
    // What is shown next to the total is another kind of figure, not a part of it.
    isDashed: index > 0 || subject.id === EXTRA,
    samples: samplesOf(points, quantity.key, share ?? 1),
    share,
    bytes: subject.bytes,
    units: subject.units,
  }))
}

/**
 * The lines of the chosen subjects, in the order of their colours. Shared lines show what a subject
 * takes of the whole location, so none can rise above the total; otherwise how full it is itself.
 */
export function buildLines(slots: (string | null)[], subjects: Subject[], metric: Metric, measured: Measurements, isShared = false): ChartLine[] {
  return slots.flatMap((id, slot) => {
    const subject = subjects.find((candidate) => candidate.id === id)
    return subject ? linesOfSubject(subject, slot, metric, measured, isShared) : []
  })
}
