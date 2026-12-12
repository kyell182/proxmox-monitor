import { formatBytes } from '../../shared/formatFigures'
import { lineClass, type ChartLine } from '../chart/chartLine'
import { summarize, type SeriesStats } from '../chart/chartStats'
import type { Metric } from '../metrics'
import { loadTone } from './loadTone'

interface LineSummaryProps {
  lines: ChartLine[]
  metric: Metric
  isLoading: boolean
}

/** What it was given and how much of that is in use, such as "2 cores" or "8 GB van 16 GB". */
function about(line: ChartLine, latest: number, format: Metric['format']): string {
  const own = latest / (line.share ?? 1)
  const amount = line.bytes ? `${formatBytes(own * line.bytes)} van ${formatBytes(line.bytes)}` : null
  const ownShare = line.share && line.bytes ? `zelf ${format(own)}` : null
  return [line.units, amount, ownShare].filter(Boolean).join(' · ')
}

function Figures({ line, stats, metric }: { line: ChartLine; stats: SeriesStats; metric: Metric }) {
  const tone = loadTone(metric, stats.latest / (line.share ?? 1))
  return (
    <>
      <span className={`history-stat__now ${tone.className}`}>
        <small>nu</small> {metric.format(stats.latest)} {tone.word && <small>{tone.word}</small>}
      </span>
      <span className="history-stat__more">gemiddeld {metric.format(stats.average)} · piek {metric.format(stats.peak)}</span>
      <span className="history-stat__more">{about(line, stats.latest, metric.format)}</span>
    </>
  )
}

function emptyText(isLoading: boolean): string {
  return isLoading ? 'wordt opgehaald…' : 'geen metingen in deze periode (uit, of een locatie via een agent)'
}

export function LineSummary({ lines, metric, isLoading }: LineSummaryProps) {
  return (
    <ul className="history-chart__summary">
      {lines.map((line) => {
        const stats = summarize(line.samples)
        return (
          <li key={line.key} className="history-stat">
            <strong className={lineClass('history-chart__key', line)}>{line.name}</strong>
            {stats ? <Figures line={line} stats={stats} metric={metric} /> : <span className="history-stat__more">{emptyText(isLoading)}</span>}
          </li>
        )
      })}
    </ul>
  )
}
