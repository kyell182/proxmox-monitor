// A bar that shows how full something is.

import { formatPercent } from '../shared/formatFigures'
import { meterTone } from './meterTone'

interface MeterProps {
  label: string
  fraction: number
  /** A guest that is off has no figure: show a dash instead of an empty bar. */
  isAvailable?: boolean
}

export function Meter({ label, fraction, isAvailable = true }: MeterProps) {
  if (!isAvailable) return <span className="muted">–</span>
  return (
    <div className="meter" role="meter" aria-label={label} aria-valuemin={0} aria-valuemax={100} aria-valuenow={Math.round(fraction * 100)}>
      <div className="meter__track">
        <div className={`meter__fill meter__fill--${meterTone(fraction)}`} style={{ width: `${Math.min(fraction, 1) * 100}%` }} />
      </div>
      <span className="meter__value">{formatPercent(fraction)}</span>
    </div>
  )
}
