import type { ChartLine } from '../chart/chartLine'
import type { Metric } from '../metrics'

const PERCENT = 100

/** Semicolons and decimal commas, as a Dutch spreadsheet expects. */
const SEPARATOR = ';'

/** A spreadsheet runs a cell that starts like a formula. */
const asText = (text: string) => `"${(/^[=+\-@]/.test(text) ? `'${text}` : text).replaceAll('"', '""')}"`

const pad = (value: number) => String(value).padStart(2, '0')

function moment(seconds: number): string {
  const date = new Date(seconds * 1000)
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())} ${pad(date.getHours())}:${pad(date.getMinutes())}`
}

/** One row per moment and one column per line. */
export function toCsv(lines: ChartLine[], metric: Metric): string {
  const isRate = metric.key === 'traffic'
  const number = (value: number) => (isRate ? String(Math.round(value)) : (value * PERCENT).toFixed(2).replace('.', ','))
  const header = ['Tijd', ...lines.map((line) => asText(`${line.name} (${isRate ? 'bit/s' : '%'})`))]
  const values = lines.map((line) => new Map(line.samples.map((sample) => [sample.time, sample.value])))
  const times = [...new Set(lines.flatMap((line) => line.samples.map((sample) => sample.time)))].sort((a, b) => a - b)
  const rows = times.map((time) => [moment(time), ...values.map((column) => (column.has(time) ? number(column.get(time)!) : ''))])
  return [header, ...rows].map((row) => row.join(SEPARATOR)).join('\r\n')
}
