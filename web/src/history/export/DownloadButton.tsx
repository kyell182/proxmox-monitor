import type { ChartLine } from '../chart/chartLine'
import type { Metric } from '../metrics'
import { toCsv } from './toCsv'

/** Lets the spreadsheet recognise the file as UTF-8. */
const BYTE_ORDER_MARK = '﻿'

function download(name: string, text: string) {
  const url = URL.createObjectURL(new Blob([BYTE_ORDER_MARK, text], { type: 'text/csv;charset=utf-8' }))
  const link = document.createElement('a')
  link.href = url
  link.download = name
  link.click()
  URL.revokeObjectURL(url)
}

export function DownloadButton({ siteName, metric, lines }: { siteName: string; metric: Metric; lines: ChartLine[] }) {
  const day = new Date().toISOString().slice(0, 10)
  return (
    <button type="button" className="small history-chart__download" disabled={lines.every((line) => line.samples.length === 0)}
      onClick={() => download(`${siteName}-${metric.label}-${day}.csv`.replaceAll(/[^\w.-]+/g, '-'), toCsv(lines, metric))}>
      Download als CSV
    </button>
  )
}
