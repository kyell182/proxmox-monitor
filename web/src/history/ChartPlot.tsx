import { useState, type PointerEvent } from 'react'
import { areaPath, GRID_FRACTIONS, linePath, type ChartRange, type Sample } from './chartGeometry'
import { formatMoment } from './chartTicks'
import { nearestSample } from './chartStats'
import type { Metric } from './metrics'

const AREA = { width: 640, height: 200 }

interface ChartPlotProps {
  metric: Metric
  series: Sample[][]
  range: ChartRange
  max: number
  label: string
}

function Tooltip({ metric, series, time, fraction }: { metric: Metric; series: Sample[][]; time: number; fraction: number }) {
  return (
    <div className="history-chart__tooltip" style={{ left: `${fraction * 100}%` }} data-flip={fraction > 0.7}>
      <strong>{formatMoment(time)}</strong>
      {metric.lines.map((line, index) => (
        <span key={line.label} className={`history-chart__key history-chart__key--${index}`}>{line.label}: {metric.format(nearestSample(series[index], time).value)}</span>
      ))}
    </div>
  )
}

export function ChartPlot({ metric, series, range, max, label }: ChartPlotProps) {
  const [hover, setHover] = useState<number | null>(null)

  function follow(event: PointerEvent<HTMLDivElement>) {
    const box = event.currentTarget.getBoundingClientRect()
    setHover(Math.min(1, Math.max(0, (event.clientX - box.left) / box.width)))
  }

  const hoverTime = hover === null ? null : range.start + hover * (range.end - range.start)
  return (
    <div className="history-chart__plot" onPointerMove={follow} onPointerLeave={() => setHover(null)}>
      <svg viewBox={`0 0 ${AREA.width} ${AREA.height}`} role="img" aria-label={label} preserveAspectRatio="none">
        {GRID_FRACTIONS.map((fraction) => (
          <line key={`h${fraction}`} className="history-chart__grid" x1="0" x2={AREA.width} y1={AREA.height * (1 - fraction)} y2={AREA.height * (1 - fraction)} />
        ))}
        {GRID_FRACTIONS.map((fraction) => (
          <line key={`v${fraction}`} className="history-chart__grid history-chart__grid--vertical" x1={AREA.width * fraction} x2={AREA.width * fraction} y1="0" y2={AREA.height} />
        ))}
        {series.map((samples, index) => (
          <g key={metric.lines[index].label}>
            {index === 0 && <path className="history-chart__area" d={areaPath(samples, AREA, range, max)} />}
            <path className={`history-chart__line history-chart__line--${index}`} d={linePath(samples, AREA, range, max)} />
          </g>
        ))}
        {hover !== null && <line className="history-chart__cursor" x1={hover * AREA.width} x2={hover * AREA.width} y1="0" y2={AREA.height} />}
      </svg>
      {hover !== null && hoverTime !== null && <Tooltip metric={metric} series={series} time={hoverTime} fraction={hover} />}
    </div>
  )
}
