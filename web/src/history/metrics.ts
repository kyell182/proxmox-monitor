// What can be drawn: processor, memory, storage and traffic.

import { formatPercent, formatPercentPrecise, formatRate } from '../shared/formatFigures'

export type MetricKey = 'cpu' | 'memory' | 'storage' | 'traffic'

/** A figure of one moment that can be drawn as a line. */
export type Quantity = 'cpu' | 'ioWait' | 'memory' | 'swap' | 'storage' | 'downloadBitsPerSecond' | 'uploadBitsPerSecond'

export type SubjectGroup = 'node' | 'guest' | 'storage'

export interface Metric {
  key: MetricKey
  label: string
  /** A fixed top of 100%, or null to scale to the data (never below minMax, so a quiet line is not blown up; both are divisible by four for the grid). */
  fixedMax: number | null
  minMax: number
  format: (value: number) => string
  /** One line per chosen subject, or two for traffic: the second is drawn dashed. */
  quantities: { key: Quantity; label: string }[]
  /** A figure Proxmox only has for a whole server, offered next to the total. */
  extra?: { label: string; quantity: Quantity; help: string }
  groups: SubjectGroup[]
  /** Set for figures that say how full or busy something is, where high is worth a colour. */
  isLoad?: boolean
  /** One sentence that says how to read the chart. */
  note?: string
}

export const METRICS: Metric[] = [
  { key: 'cpu', isLoad: true, label: 'Processor', fixedMax: null, minMax: 0.04, format: formatPercentPrecise, quantities: [{ key: 'cpu', label: 'Processor' }], extra: { label: 'Wachten op schijf', quantity: 'ioWait', help: 'Wachten op schijf (streepjeslijn) is de tijd dat de processor niets kan doen omdat de schijf niet volgt. Het telt niet mee in Totaal.' }, groups: ['node', 'guest'] },
  { key: 'memory', isLoad: true, label: 'Geheugen', fixedMax: 1, minMax: 1, format: formatPercent, quantities: [{ key: 'memory', label: 'Geheugen' }], extra: { label: 'Swap', quantity: 'swap', help: 'Swap (streepjeslijn) is geheugen dat tijdelijk op de schijf staat. Het telt niet mee in Totaal.' }, groups: ['node', 'guest'] },
  { key: 'storage', isLoad: true, label: 'Opslag', fixedMax: 1, minMax: 1, format: formatPercent, quantities: [{ key: 'storage', label: 'Opslag' }], groups: ['storage'] },
  {
    key: 'traffic',
    label: 'Verkeer',
    fixedMax: null,
    minMax: 8_000,
    format: formatRate,
    quantities: [
      { key: 'downloadBitsPerSecond', label: 'download' },
      { key: 'uploadBitsPerSecond', label: 'upload' },
    ],
    groups: ['node', 'guest'],
    note: 'Volle lijn: download. Streepjeslijn: upload.',
  },
]
