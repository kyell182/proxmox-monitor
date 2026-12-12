import { formatPercent, formatRate } from '../shared/formatFigures'
import type { HistoryPoint } from './history'

export type MetricKey = 'cpu' | 'memory' | 'storage' | 'traffic'

export interface Metric {
  key: MetricKey
  label: string
  /** A fixed top of 100%, or null to scale to the data. */
  fixedMax: number | null
  format: (value: number) => string
  /** One or two lines; the first is drawn strongest. */
  lines: { label: string; pick: (point: HistoryPoint) => number }[]
}

export const METRICS: Metric[] = [
  { key: 'cpu', label: 'Processor', fixedMax: 1, format: formatPercent, lines: [{ label: 'Processor', pick: (point) => point.cpu }] },
  { key: 'memory', label: 'Geheugen', fixedMax: 1, format: formatPercent, lines: [{ label: 'Geheugen', pick: (point) => point.memory }] },
  { key: 'storage', label: 'Opslag', fixedMax: 1, format: formatPercent, lines: [{ label: 'Opslag', pick: (point) => point.storage }] },
  {
    key: 'traffic',
    label: 'Verkeer',
    fixedMax: null,
    format: formatRate,
    lines: [
      { label: 'Download', pick: (point) => point.downloadBitsPerSecond },
      { label: 'Upload', pick: (point) => point.uploadBitsPerSecond },
    ],
  },
]
