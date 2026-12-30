// Arranging the map of one block.

import { Suspense, lazy, useState } from 'react'
import { GRID, chosenGuests } from '../../../screens/grid/blocks'
import type { Size } from '../../../screens/grid/canvas'
import type { Block } from '../../../screens/screen'
import type { Site } from '../../../sites/site'

const TrafficMap = lazy(() => import('../../../map/TrafficMap').then((module) => ({ default: module.TrafficMap })))

/** The map of one block: move its boxes, and zoom and drag to the part the screen should show. */
interface MapFramingProps {
  site: Site
  block: Block
  canvas: Size
  onChange: (changes: Partial<Block>) => void
}

export function MapFraming({ site, block, canvas, onChange }: MapFramingProps) {
  const [resets, setResets] = useState(0)
  const showAll = () => {
    onChange({ region: null })
    setResets(resets + 1)
  }
  return (
    <div className="map-framing">
      <p className="muted">
        Zoom en sleep hieronder naar het stuk dat het scherm moet tonen. Kaders kun je ook verslepen.
        {block.region && <button type="button" className="quiet small" onClick={showAll}>Hele kaart tonen</button>}
      </p>
      <div className="map-framing__box" style={{ aspectRatio: `${(block.w * canvas.width) / GRID.columns} / ${(block.h * canvas.height) / GRID.rows}` }}>
        <Suspense fallback={<p className="muted">Kaart laden…</p>}>
          <TrafficMap key={`${block.id}-${resets}`} site={site} only={chosenGuests(site, block).map((guest) => guest.id)} region={block.region} onRegion={(region) => onChange({ region })}
            positions={block.positions} onPositions={(positions) => onChange({ positions })} isFixed />
        </Suspense>
      </div>
    </div>
  )
}
