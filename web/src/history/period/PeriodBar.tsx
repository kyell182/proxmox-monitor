// Which period is shown, with going back and zooming out.

import { InfoTip } from '../../shared/InfoTip'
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
    <div className="period-bar info-tip-area">
      {canGoBack && <button type="button" className="small outline-accent" onClick={onBack}>← Terug</button>}
      <button type="button" className="small" disabled={!wider} onClick={() => wider && onZoom(wider)}>Uitzoomen</button>
      <p className="muted">{formatMoment(shown.range.start)} tot {formatMoment(shown.range.end)}</p>
      <InfoTip>
        {step && <span>Hier staat {step}.</span>}
        <span>Sleep in een grafiek om in te zoomen, of spreid twee vingers op een aanraakscherm.</span>
        <span>Dubbelklik om uit te zoomen.</span>
      </InfoTip>
    </div>
  )
}
