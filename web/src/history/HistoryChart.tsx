import { useState } from 'react'
import { linePath, niceMax } from './chartGeometry'
import { TIMEFRAMES } from './history'
import { METRICS, type Metric } from './metrics'
import { useHistory } from './useHistory'
import './history.css'

const SECONDS_PER_HOUR = 3600
const AREA = { width: 640, height: 180 }

function ChartLines({ metric, points, timeframe }: { metric: Metric; points: NonNullable<ReturnType<typeof useHistory>['points']>; timeframe: (typeof TIMEFRAMES)[number] }) {
  const end = Math.floor(Date.now() / 1000)
  const range = { start: end - timeframe.hours * SECONDS_PER_HOUR, end }
  const series = metric.lines.map((line) => points.map((point) => ({ time: point.time, value: line.pick(point) })))
  const max = metric.fixedMax ?? niceMax(series.flat().map((sample) => sample.value))
  return (
    <figure className="history-chart__figure">
      <svg viewBox={`0 0 ${AREA.width} ${AREA.height}`} role="img" aria-label={`${metric.label}, laatste ${timeframe.label.toLowerCase()}`} preserveAspectRatio="none">
        <line className="history-chart__grid" x1="0" x2={AREA.width} y1={AREA.height / 2} y2={AREA.height / 2} />
        {series.map((samples, index) => (
          <path key={metric.lines[index].label} className={`history-chart__line history-chart__line--${index}`} d={linePath(samples, AREA, range, max)} />
        ))}
      </svg>
      <figcaption className="history-chart__scale muted">
        <span>{metric.format(max)}</span>
        <span>{metric.format(0)}</span>
      </figcaption>
      <p className="history-chart__legend muted">
        {metric.lines.map((line, index) => <span key={line.label} className={`history-chart__key history-chart__key--${index}`}>{line.label}</span>)}
      </p>
    </figure>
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
      {points && points.length >= 2 ? <ChartLines metric={metric} points={points} timeframe={timeframe} /> : <p className="muted">{hasFailed ? 'Geschiedenis kon niet worden opgehaald.' : 'Proxmox heeft hier nog geen metingen van.'}</p>}
    </section>
  )
}
