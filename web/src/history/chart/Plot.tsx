// One graph with its axis.

import type { Metric } from '../metrics'
import type { Shown } from '../period/period'
import { GRID_FRACTIONS, niceMax } from './chartGeometry'
import type { ChartLine } from './chartLine'
import { ChartPlot } from './ChartPlot'
import { timeTicks } from './chartTicks'

const HEADROOM = 1.15

/** The top of the y axis: fixed for the metric, or just above the highest of these lines. */
export function scaleMax(metric: Metric, lines: ChartLine[]): number {
  const values = lines.flatMap((line) => line.samples.map((sample) => sample.value * HEADROOM))
  return metric.fixedMax ?? Math.max(metric.minMax, niceMax(values))
}

interface PlotProps {
  metric: Metric
  lines: ChartLine[]
  shown: Shown
  max: number
  label: string
}

/** The drawing with its two axes. */
export function Plot({ metric, lines, shown, max, label }: PlotProps) {
  const { start, end } = shown.range
  return (
    <>
      <div className="history-chart__body">
        <div className="history-chart__yaxis muted" aria-hidden="true">
          {[...GRID_FRACTIONS].reverse().map((fraction) => (
            <span key={fraction}>{metric.format(max * fraction)}</span>
          ))}
        </div>
        <ChartPlot lines={lines} range={shown.range} max={max} format={metric.format} label={label} />
      </div>
      <div className="history-chart__xaxis muted" aria-hidden="true">
        {timeTicks(start, end).map((tick) => (
          <span key={tick.fraction} style={{ left: `${tick.fraction * 100}%` }}>{tick.label}</span>
        ))}
      </div>
    </>
  )
}
