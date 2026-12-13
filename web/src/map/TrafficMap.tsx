import '@xyflow/react/dist/style.css'
import { useRef, useState } from 'react'
import type { Site } from '../sites/site'
import { MapCanvas } from './MapCanvas'
import { forgetPositions, layoutKey } from './storedPositions'
import { useFullscreen } from './view/useFullscreen'
import { useMapView } from './view/useMapView'
import './map.css'
import './boxes/nodes.css'

interface TrafficMapProps {
  site: Site
  /** The ids of the machines to draw, when a screen spreads them over several maps. */
  only?: string[]
  /** For a screen: the standard view, not what somebody arranged in this browser. */
  isFixed?: boolean
}

export function TrafficMap({ site, only, isFixed = false }: TrafficMapProps) {
  const frame = useRef<HTMLElement>(null)
  const { isFullscreen, toggle } = useFullscreen(frame)
  const { view, change } = useMapView(site, isFixed)
  const [resets, setResets] = useState(0)
  const reset = () => {
    forgetPositions(layoutKey(site.id, view.groupBy))
    setResets(resets + 1)
  }

  return (
    <section ref={frame} className={`card traffic-map ${isFullscreen ? 'traffic-map--full' : ''}`} aria-label="Kaart van het netwerk">
      <div className="card__head">
        <h2>Kaart</h2>
        <div className="actions">
          <button className="quiet small" onClick={reset}>Indeling herstellen</button>
          <button className="small" aria-pressed={isFullscreen} onClick={toggle}>{isFullscreen ? 'Sluit volledig scherm' : 'Volledig scherm'}</button>
        </div>
      </div>
      <div className="traffic-map__canvas">
        {/* Drawn anew for another choice, so the boxes take their new places and the map fits again. */}
        <MapCanvas key={`${view.groupBy}-${view.hideStopped}-${resets}`} site={site} view={view} only={only} isFixed={isFixed} onViewChange={change} />
      </div>
    </section>
  )
}
