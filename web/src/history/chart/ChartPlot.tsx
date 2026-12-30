// Draws the lines and handles pointing and zooming on them.

import { useState, type PointerEvent } from 'react'
import { zoomOut, zoomRange } from '../period/period'
import { areaPath, GRID_FRACTIONS, linePath, type ChartRange } from './chartGeometry'
import { lineClass, seriesStyle, type ChartLine } from './chartLine'
import { useChartSync } from './ChartSync'
import { nearestSample } from './chartStats'
import { formatMoment } from './chartTicks'
import { fractionOf, useDrag, type Selection } from './useDrag'
import { usePinch } from './usePinch'

const AREA = { width: 640, height: 200 }

interface ChartPlotProps {
  lines: ChartLine[]
  range: ChartRange
  max: number
  format: (value: number) => string
  label: string
}

interface TooltipProps {
  lines: ChartLine[]
  time: number
  fraction: number
  format: (value: number) => string
}

/** More than this would not fit beside the chart. */
const TOOLTIP_LINES = 10

function Tooltip({ lines, time, fraction, format }: TooltipProps) {
  const measured = lines.filter((line) => line.samples.length > 0).map((line) => ({ line, value: nearestSample(line.samples, time).value }))
  const shown = measured.length > TOOLTIP_LINES ? [...measured].sort((first, second) => second.value - first.value).slice(0, TOOLTIP_LINES) : measured
  return (
    <div className="history-chart__tooltip" style={{ left: `${fraction * 100}%` }} data-flip={fraction > 0.7}>
      <strong>{formatMoment(time)}</strong>
      {shown.map(({ line, value }) => (
        <span key={line.key} className={lineClass('history-chart__key', line)} style={seriesStyle(line.slot)}>{line.name}: {format(value)}</span>
      ))}
      {measured.length > shown.length && <span className="muted">en nog {measured.length - shown.length}</span>}
    </div>
  )
}

function Grid() {
  return (
    <>
      {GRID_FRACTIONS.map((fraction) => (
        <line key={`h${fraction}`} className="history-chart__grid" x1="0" x2={AREA.width} y1={AREA.height * (1 - fraction)} y2={AREA.height * (1 - fraction)} />
      ))}
      {GRID_FRACTIONS.map((fraction) => (
        <line key={`v${fraction}`} className="history-chart__grid history-chart__grid--vertical" x1={AREA.width * fraction} x2={AREA.width * fraction} y1="0" y2={AREA.height} />
      ))}
    </>
  )
}

/** The dragged stretch and the line at the moment being pointed at, in this chart or another. */
function Overlay({ selection, at }: { selection: Selection | null; at: number | null }) {
  return (
    <>
      {selection && <rect className="history-chart__selection" x={Math.min(selection.from, selection.to) * AREA.width} width={Math.abs(selection.to - selection.from) * AREA.width} y="0" height={AREA.height} />}
      {at !== null && <line className="history-chart__cursor" x1={at * AREA.width} x2={at * AREA.width} y1="0" y2={AREA.height} />}
    </>
  )
}

export function ChartPlot({ lines, range, max, format, label }: ChartPlotProps) {
  const { hoverTime, setHoverTime, onZoom } = useChartSync()
  const [isPointed, setIsPointed] = useState(false)
  const span = range.end - range.start
  const timeAt = (fraction: number) => range.start + fraction * span
  const zoomTo = onZoom && ((from: number, to: number) => onZoom(zoomRange(timeAt(from), timeAt(to))))
  const drag = useDrag(zoomTo)
  const pinch = usePinch({ zoomIn: zoomTo, zoomOut: widen })
  const selection = drag.selection ?? pinch.preview
  const at = hoverTime === null ? null : (hoverTime - range.start) / span

  function follow(event: PointerEvent<HTMLDivElement>) {
    setIsPointed(true)
    setHoverTime(timeAt(fractionOf(event)))
    drag.move(event)
    pinch.move(event)
  }

  function press(event: PointerEvent<HTMLDivElement>) {
    drag.start(event)
    pinch.start(event)
  }

  function release() {
    drag.finish()
    pinch.finish()
  }

  function widen() {
    const wider = zoomOut(range, Math.floor(Date.now() / 1000))
    if (wider) onZoom?.(wider)
  }

  function leave() {
    setIsPointed(false)
    setHoverTime(null)
  }

  return (
    <div className={`history-chart__plot ${onZoom ? 'history-chart__plot--zoomable' : ''}`} onPointerDown={press} onPointerUp={release} onPointerCancel={pinch.cancel} onPointerMove={follow} onPointerLeave={leave} onDoubleClick={widen}>
      <svg viewBox={`0 0 ${AREA.width} ${AREA.height}`} role="img" aria-label={label} preserveAspectRatio="none">
        <Grid />
        {lines.map((line) => (
          <g key={line.key} style={seriesStyle(line.slot)}>
            {lines.length === 1 && <path className={lineClass('history-chart__area', line)} d={areaPath(line.samples, AREA, range, max)} />}
            <path className={lineClass('history-chart__line', line)} d={linePath(line.samples, AREA, range, max)} />
          </g>
        ))}
        <Overlay selection={selection} at={at} />
      </svg>
      {isPointed && at !== null && !selection && <Tooltip lines={lines} time={hoverTime!} fraction={at} format={format} />}
    </div>
  )
}
