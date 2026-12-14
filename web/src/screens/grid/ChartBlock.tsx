import { Plot, scaleMax } from '../../history/chart/Plot'
import { TIMEFRAMES, type Timeframe } from '../../history/history'
import { buildLines } from '../../history/lines/buildLines'
import { buildSubjects, TOTAL } from '../../history/lines/subjects'
import { METRICS, type MetricKey } from '../../history/metrics'
import { resolve, within } from '../../history/period/period'
import { useHistory } from '../../history/useHistory'
import type { Site } from '../../sites/site'
import '../../history/history.css'

interface ChartBlockProps {
  site: Site
  metricKey: MetricKey
  period: Timeframe
}

/** One chart of a whole location that takes the shape of its block. */
export function ChartBlock({ site, metricKey, period }: ChartBlockProps) {
  const metric = METRICS.find((entry) => entry.key === metricKey)!
  const shown = resolve({ preset: period }, Math.floor(Date.now() / 1000))
  const { points } = useHistory(site.id, shown.timeframe)
  const totals = within(points ?? [], shown.range)
  const lines = buildLines([TOTAL], buildSubjects(site, metric, totals), metric, { totals, lines: {} }, true)
  const last = totals[totals.length - 1]
  const label = TIMEFRAMES.find((entry) => entry.value === period)!.label.toLowerCase()
  return (
    <section className={`card screen-tile-chart history-chart history-chart--${metric.key}`}>
      <div className="screen-tile-chart__head">
        <h2>{metric.label} <span className="muted">laatste {label}</span></h2>
        {last && <strong>{metric.quantities.map((quantity) => metric.format(Number(last[quantity.key as keyof typeof last] ?? 0))).join(' / ')}</strong>}
      </div>
      {totals.length >= 2 ? <Plot metric={metric} lines={lines} shown={shown} max={scaleMax(metric, lines)} label={`${metric.label}, ${shown.name}`} /> : <p className="muted">{points === null ? 'Laden…' : 'Nog geen metingen.'}</p>}
    </section>
  )
}
