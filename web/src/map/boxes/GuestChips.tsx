// The small labels on the box of a guest.

import { meterTone } from '../../guests/meterTone'
import { formatPercent, formatBoth } from '../../shared/formatFigures'
import type { GuestData } from '../mapTypes'

function FigureChip({ label, fraction }: { label: string; fraction: number }) {
  return (
    <span className={`map-chip map-chip--${meterTone(fraction)}`}>
      {label} {formatPercent(fraction)}
    </span>
  )
}

/** The small badges at the bottom of a guest. A guest that is off has no figures. */
export function GuestChips({ guest }: { guest: GuestData }) {
  const isRunning = guest.status === 'running'
  if (!isRunning && !guest.ip) return null
  return (
    <span className="map-chips">
      {isRunning && <FigureChip label="CPU" fraction={guest.cpu} />}
      {isRunning && <FigureChip label="RAM" fraction={guest.memory} />}
      {guest.traffic && <span className="map-chip">{formatBoth(guest.traffic)}</span>}
      {guest.ip && <span className="map-chip">{guest.ip}</span>}
    </span>
  )
}
