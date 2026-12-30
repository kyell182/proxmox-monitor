// Writes the lines as CSV, readable by a Dutch spreadsheet.

import { asText, SEPARATOR } from '../../shared/csv'
import type { ChartLine } from '../chart/chartLine'
import type { Metric } from '../metrics'

const PERCENT = 100

const pad = (value: number) => String(value).padStart(2, '0')

function moment(seconds: number): string {
  const date = new Date(seconds * 1000)
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())} ${pad(date.getHours())}:${pad(date.getMinutes())}`
}

/** One row per moment and one column per line, with decimal commas. */
export function toCsv(lines: ChartLine[], metric: Metric): string {
  const isRate = metric.key === 'traffic'
  const number = (value: number) => (isRate ? String(Math.round(value)) : (value * PERCENT).toFixed(2).replace('.', ','))
  const header = ['Tijd', ...lines.map((line) => asText(`${line.name} (${isRate ? 'bit/s' : '%'})`))]
  const values = lines.map((line) => new Map(line.samples.map((sample) => [sample.time, sample.value])))
  const times = [...new Set(lines.flatMap((line) => line.samples.map((sample) => sample.time)))].sort((a, b) => a - b)
  const rows = times.map((time) => [moment(time), ...values.map((column) => (column.has(time) ? number(column.get(time)!) : ''))])
  return [header, ...rows].map((row) => row.join(SEPARATOR)).join('\r\n')
}
