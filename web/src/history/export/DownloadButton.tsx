// Saves what the graph shows as a file.

import { downloadCsv } from '../../shared/csv'
import type { ChartLine } from '../chart/chartLine'
import type { Metric } from '../metrics'
import { toCsv } from './toCsv'

export function DownloadButton({ siteName, metric, lines }: { siteName: string; metric: Metric; lines: ChartLine[] }) {
  const day = new Date().toISOString().slice(0, 10)
  return (
    <button type="button" className="small history-chart__download" disabled={lines.every((line) => line.samples.length === 0)}
      onClick={() => downloadCsv(`${siteName}-${metric.label}-${day}.csv`, toCsv(lines, metric))}>
      Download als CSV
    </button>
  )
}
