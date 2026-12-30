// Remembers grouping and hiding, per location.

import { useState } from 'react'
import type { Site } from '../../sites/site'
import { defaultView, type MapView } from '../build/mapView'

const KEY_PREFIX = 'proxmox-monitor:map-view:'

function load(site: Site): MapView {
  try {
    return { ...defaultView(site), ...(JSON.parse(localStorage.getItem(KEY_PREFIX + site.id) ?? '{}') as Partial<MapView>) }
  } catch {
    return defaultView(site)
  }
}

/** How the person wants the map of a location shown, remembered for next time. */
export function useMapView(site: Site, isFixed = false) {
  const [view, setView] = useState(() => (isFixed ? defaultView(site) : load(site)))
  const change = (wanted: Partial<MapView>) => {
    const next = { ...view, ...wanted }
    localStorage.setItem(KEY_PREFIX + site.id, JSON.stringify(next))
    setView(next)
  }
  return { view, change }
}
