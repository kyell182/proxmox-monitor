// The figures of many lines, as a table.

import { lineClass, seriesStyle, type ChartLine } from '../../chart/chartLine'
import { summarize } from '../../chart/chartStats'
import type { Metric } from '../../metrics'
import { about, emptyText } from './LineSummary'
import { loadTone } from './loadTone'

interface LineListProps {
  lines: ChartLine[]
  metric: Metric
  isLoading: boolean
}

function Row({ line, metric, isLoading }: { line: ChartLine; metric: Metric; isLoading: boolean }) {
  const stats = summarize(line.samples)
  const tone = loadTone(metric, (stats?.latest ?? 0) / (line.share ?? 1))
  return (
    <tr className={lineClass('line-list__row', line)} style={seriesStyle(line.slot)}>
      <td>
        <strong className={lineClass('history-chart__key', line)} style={seriesStyle(line.slot)}>{line.name}</strong>
        <span className="history-stat__more">{stats ? about(line, stats.latest, metric.format) : emptyText(isLoading)}</span>
      </td>
      <td className={tone.className}>{stats ? `${metric.format(stats.latest)} ${tone.word}` : '–'}</td>
      <td>{stats ? metric.format(stats.average) : '–'}</td>
      <td>{stats ? metric.format(stats.peak) : '–'}</td>
    </tr>
  )
}

/** Many lines as one row each, in a box that scrolls. */
export function LineList({ lines, metric, isLoading }: LineListProps) {
  return (
    <div className="table-scroll line-list">
      <table className="guest-table compare-table">
        <thead>
          <tr><th>Naam</th><th>Nu</th><th>Gemiddeld</th><th>Piek</th></tr>
        </thead>
        <tbody>
          {lines.map((line) => <Row key={line.key} line={line} metric={metric} isLoading={isLoading} />)}
        </tbody>
      </table>
    </div>
  )
}
