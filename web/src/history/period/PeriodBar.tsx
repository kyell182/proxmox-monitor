import type { ChartRange } from '../chart/chartGeometry'
import { formatMoment } from '../chart/chartTicks'
import { zoomOut, type Shown } from './period'

interface PeriodBarProps {
  shown: Shown
  step: string | null
  canGoBack: boolean
  onBack: () => void
  onZoom: (range: ChartRange) => void
}

/** Says which stretch of time is on screen, and leads out or back after zooming. */
export function PeriodBar({ shown, step, canGoBack, onBack, onZoom }: PeriodBarProps) {
  const wider = zoomOut(shown.range, Math.floor(Date.now() / 1000))
  return (
    <div className="period-bar">
      {canGoBack && <button type="button" className="small outline-accent" onClick={onBack}>← Terug</button>}
      <button type="button" className="small" disabled={!wider} onClick={() => wider && onZoom(wider)}>Uitzoomen</button>
      <p className="muted">
        {formatMoment(shown.range.start)} tot {formatMoment(shown.range.end)}
        {step && ` · ${step}`}
        <span className="period-bar__hint"> · sleep in een grafiek om in te zoomen, dubbelklik om uit te zoomen</span>
      </p>
    </div>
  )
}
