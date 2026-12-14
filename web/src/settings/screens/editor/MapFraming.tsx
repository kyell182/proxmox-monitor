import { Suspense, lazy, useState } from 'react'
import { GRID, chosenGuests } from '../../../screens/grid/blocks'
import type { Block } from '../../../screens/screen'
import type { Site } from '../../../sites/site'
import { TV_WIDTH } from '../preview/usePreviewWindow'

const TrafficMap = lazy(() => import('../../../map/TrafficMap').then((module) => ({ default: module.TrafficMap })))

const CELL_WIDTH = TV_WIDTH / GRID.columns
const CELL_HEIGHT = (TV_WIDTH * 9) / 16 / GRID.rows

/** The map of one block, to zoom and drag to the part the screen should show. */
export function MapFraming({ site, block, onChange }: { site: Site; block: Block; onChange: (changes: Partial<Block>) => void }) {
  const [resets, setResets] = useState(0)
  const showAll = () => {
    onChange({ region: null })
    setResets(resets + 1)
  }
  return (
    <div className="map-framing">
      <p className="muted">
        Zoom en sleep hieronder naar het stuk dat het scherm moet tonen.
        {block.region && <button type="button" className="quiet small" onClick={showAll}>Hele kaart tonen</button>}
      </p>
      <div className="map-framing__box" style={{ aspectRatio: `${block.w * CELL_WIDTH} / ${block.h * CELL_HEIGHT}` }}>
        <Suspense fallback={<p className="muted">Kaart laden…</p>}>
          <TrafficMap key={`${block.id}-${resets}`} site={site} only={chosenGuests(site, block).map((guest) => guest.id)} region={block.region} onRegion={(region) => onChange({ region })} isFixed />
        </Suspense>
      </div>
    </div>
  )
}
