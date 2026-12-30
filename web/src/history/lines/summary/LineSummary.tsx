// The figures of the lines that are on.

import { formatBytes } from '../../../shared/formatFigures'
import { lineClass, seriesStyle, type ChartLine } from '../../chart/chartLine'
import { summarize, type SeriesStats } from '../../chart/chartStats'
import type { Metric } from '../../metrics'
import { loadTone } from './loadTone'
import { LineList } from './LineList'
import './summary.css'

interface LineSummaryProps {
  lines: ChartLine[]
  metric: Metric
  isLoading: boolean
}

/** What it was given and how much of that is in use, such as "2 cores" or "8 GB van 16 GB". */
export function about(line: ChartLine, latest: number, format: Metric['format']): string {
  const own = latest / (line.share ?? 1)
  const amount = line.bytes ? `${formatBytes(own * line.bytes)} van ${formatBytes(line.bytes)}` : null
  const ownShare = line.share && line.bytes ? `zelf ${format(own)}` : null
  return [line.units, amount, ownShare].filter(Boolean).join(' · ')
}

function Figure({ label, value, tone }: { label: string; value: string; tone?: ReturnType<typeof loadTone> }) {
  return (
    <div>
      <dt>{label}</dt>
      <dd className={tone?.className}>
        {value} {tone?.word && <small>{tone.word}</small>}
      </dd>
    </div>
  )
}

/** How full or busy it is now, green, amber or red. The figure next to it says the same in words. */
function LoadBar({ fraction, tone }: { fraction: number; tone: string }) {
  return (
    <div className="history-stat__bar" aria-hidden="true">
      <span className={tone} style={{ width: `${Math.min(fraction, 1) * 100}%` }} />
    </div>
  )
}

/** Now, on average and at its highest, side by side under their own labels. */
function Figures({ line, stats, metric }: { line: ChartLine; stats: SeriesStats; metric: Metric }) {
  const own = stats.latest / (line.share ?? 1)
  const tone = loadTone(metric, own)
  return (
    <>
      <dl className="history-stat__figures">
        <Figure label="Nu" value={metric.format(stats.latest)} tone={tone} />
        <Figure label="Gemiddeld" value={metric.format(stats.average)} />
        <Figure label="Piek" value={metric.format(stats.peak)} />
      </dl>
      {metric.isLoad && <LoadBar fraction={own} tone={tone.className} />}
    </>
  )
}

export function emptyText(isLoading: boolean): string {
  return isLoading ? 'wordt opgehaald…' : 'geen metingen in deze periode'
}

/** Above this many lines tiles would push the chart out of sight. */
const MOST_TILES = 8

export function LineSummary({ lines, metric, isLoading }: LineSummaryProps) {
  if (lines.length > MOST_TILES) return <LineList lines={lines} metric={metric} isLoading={isLoading} />
  return (
    <ul className="history-chart__summary">
      {lines.map((line) => {
        const stats = summarize(line.samples)
        return (
          <li key={line.key} className={lineClass('history-stat', line)} style={seriesStyle(line.slot)}>
            <p className="history-stat__head">
              <strong className={lineClass('history-chart__key', line)}>{line.name}</strong>
              {stats && <span className="history-stat__more">{about(line, stats.latest, metric.format)}</span>}
            </p>
            {stats ? <Figures line={line} stats={stats} metric={metric} /> : <span className="history-stat__more">{emptyText(isLoading)}</span>}
          </li>
        )
      })}
    </ul>
  )
}
