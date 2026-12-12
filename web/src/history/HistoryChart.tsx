import { useState } from 'react'
import { ChartPlot } from './ChartPlot'
import { GRID_FRACTIONS, niceMax } from './chartGeometry'
import { summarize } from './chartStats'
import { timeTicks } from './chartTicks'
import { TIMEFRAMES } from './history'
import { METRICS, type Metric } from './metrics'
import { useHistory } from './useHistory'
import './history.css'

const SECONDS_PER_HOUR = 3600
const HEADROOM = 1.15

type Points = NonNullable<ReturnType<typeof useHistory>['points']>
type TimeframeOption = (typeof TIMEFRAMES)[number]

function Summary({ metric, series }: { metric: Metric; series: ReturnType<typeof buildSeries> }) {
  return (
    <ul className="history-chart__summary">
      {metric.lines.map((line, index) => {
        const stats = summarize(series[index])
        if (!stats) return null
        return (
          <li key={line.label} className={`history-chart__key history-chart__key--${index}`}>
            <strong>{line.label}</strong> nu {metric.format(stats.latest)} · gemiddeld {metric.format(stats.average)} · piek {metric.format(stats.peak)}
          </li>
        )
      })}
    </ul>
  )
}

function buildSeries(metric: Metric, points: Points) {
  return metric.lines.map((line) => points.map((point) => ({ time: point.time, value: line.pick(point) })))
}

function Figure({ metric, points, timeframe }: { metric: Metric; points: Points; timeframe: TimeframeOption }) {
  const end = Math.floor(Date.now() / 1000)
  const range = { start: end - timeframe.hours * SECONDS_PER_HOUR, end }
  const series = buildSeries(metric, points)
  const highest = Math.max(...series.flat().map((sample) => sample.value))
  const max = metric.fixedMax ?? Math.max(metric.minMax, niceMax([highest * HEADROOM]))
  return (
    <>
      <Summary metric={metric} series={series} />
      <div className="history-chart__body">
        <div className="history-chart__yaxis muted" aria-hidden="true">
          {[...GRID_FRACTIONS].reverse().map((fraction) => (
            <span key={fraction}>{metric.format(max * fraction)}</span>
          ))}
        </div>
        <ChartPlot metric={metric} series={series} range={range} max={max} label={`${metric.label}, laatste ${timeframe.label.toLowerCase()}`} />
      </div>
      <div className="history-chart__xaxis muted" aria-hidden="true">
        {timeTicks(range.start, range.end, timeframe.value).map((tick) => (
          <span key={tick.fraction} style={{ left: `${tick.fraction * 100}%` }}>{tick.label}</span>
        ))}
      </div>
    </>
  )
}

export function HistoryChart({ siteId }: { siteId: string }) {
  const [metric, setMetric] = useState<Metric>(METRICS[0])
  const [timeframe, setTimeframe] = useState(TIMEFRAMES[1])
  const { points, hasFailed } = useHistory(siteId, timeframe.value)
  return (
    <section className="card history-chart" aria-labelledby="history-title">
      <div className="history-chart__head">
        <h2 id="history-title">Verloop</h2>
        <div className="actions" role="group" aria-label="Wat">
          {METRICS.map((item) => (
            <button key={item.key} className={`small ${item === metric ? 'outline-accent' : ''}`} aria-pressed={item === metric} onClick={() => setMetric(item)}>{item.label}</button>
          ))}
        </div>
        <div className="actions" role="group" aria-label="Periode">
          {TIMEFRAMES.map((item) => (
            <button key={item.value} className={`small ${item === timeframe ? 'outline-accent' : ''}`} aria-pressed={item === timeframe} onClick={() => setTimeframe(item)}>{item.label}</button>
          ))}
        </div>
      </div>
      {points && points.length >= 2 ? <Figure metric={metric} points={points} timeframe={timeframe} /> : <p className="muted">{hasFailed ? 'Geschiedenis kon niet worden opgehaald.' : 'Proxmox heeft hier nog geen metingen van.'}</p>}
    </section>
  )
}
