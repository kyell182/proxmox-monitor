// The tiny graph of the last day on a location card.

import { linePath } from './chart/chartGeometry'
import type { HistoryPoint } from './history'
import { useHistory } from './useHistory'
import './history.css'

const HOURS = 24
const SECONDS_PER_HOUR = 3600
const AREA = { width: 200, height: 36 }

export function Sparkline({ siteId }: { siteId: string }) {
  const { points } = useHistory(siteId, 'day')
  if (!points || points.length < 2) return null
  const end = Math.floor(Date.now() / 1000)
  const range = { start: end - HOURS * SECONDS_PER_HOUR, end }
  const line = (pick: (point: HistoryPoint) => number) =>
    linePath(points.map((point) => ({ time: point.time, value: pick(point) })), AREA, range, 1)
  return (
    <svg className="sparkline" viewBox={`0 0 ${AREA.width} ${AREA.height}`} role="img" aria-label="Processor en geheugen, laatste 24 uur" preserveAspectRatio="none">
      <path className="sparkline__line sparkline__line--soft" d={line((point) => point.memory)} />
      <path className="sparkline__line" d={line((point) => point.cpu)} />
    </svg>
  )
}
