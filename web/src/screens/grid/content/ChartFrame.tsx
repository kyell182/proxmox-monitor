// A graph sized to its block.

import type { ReactNode } from 'react'
import { Plot, scaleMax } from '../../../history/chart/Plot'
import type { ChartLine } from '../../../history/chart/chartLine'
import { TIMEFRAMES, type Timeframe } from '../../../history/history'
import type { Metric } from '../../../history/metrics'
import type { Shown } from '../../../history/period/period'
import '../../../history/history.css'

interface ChartFrameProps {
  metric: Metric
  period: Timeframe
  lines: ChartLine[]
  shown: Shown
  /** Shown instead of the drawing when there is nothing to draw yet. */
  missing: string | null
  /** Next to the title: the latest figure, or which line is which. */
  children: ReactNode
}

/** A chart that takes the shape of its block: a title and the drawing under it. */
export function ChartFrame({ metric, period, lines, shown, missing, children }: ChartFrameProps) {
  const label = TIMEFRAMES.find((entry) => entry.value === period)!.label.toLowerCase()
  return (
    <section className={`card screen-tile-chart history-chart history-chart--${metric.key}`}>
      <div className="screen-tile-chart__head">
        <h2>{metric.label} <span className="muted">laatste {label}</span></h2>
        {children}
      </div>
      {missing === null ? <Plot metric={metric} lines={lines} shown={shown} max={scaleMax(metric, lines)} label={`${metric.label}, ${shown.name}`} /> : <p className="muted">{missing}</p>}
    </section>
  )
}
