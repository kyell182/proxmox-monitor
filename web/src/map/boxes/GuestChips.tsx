import { meterTone } from '../../guests/meterTone'
import { formatPercent } from '../../shared/formatFigures'
import type { GuestData } from '../mapTypes'

function FigureChip({ label, fraction }: { label: string; fraction: number }) {
  return (
    <span className={`map-chip map-chip--${meterTone(fraction)}`}>
      {label} {formatPercent(fraction)}
    </span>
  )
}

/** The small badges on the bottom edge of a guest. A guest that is off has no figures. */
export function GuestChips({ guest }: { guest: GuestData }) {
  return (
    <span className="map-chips">
      {guest.status === 'running' && <FigureChip label="CPU" fraction={guest.cpu} />}
      {guest.status === 'running' && <FigureChip label="RAM" fraction={guest.memory} />}
      {guest.ip && <span className="map-chip">{guest.ip}</span>}
    </span>
  )
}
