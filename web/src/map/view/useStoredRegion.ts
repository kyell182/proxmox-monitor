// Remembers where was zoomed in.

import { useState } from 'react'
import type { MapRegion } from './region'

const KEY_PREFIX = 'proxmox-monitor:map-region:'

function load(key: string): MapRegion | null {
  try {
    return JSON.parse(localStorage.getItem(KEY_PREFIX + key) ?? 'null') as MapRegion | null
  } catch {
    return null
  }
}

/** Where this browser was zoomed in on a map, remembered for next time. */
export function useStoredRegion(key: string) {
  const [stored, setStored] = useState(() => ({ key, region: load(key) }))
  const remember = (region: MapRegion | null) => {
    if (region) localStorage.setItem(KEY_PREFIX + key, JSON.stringify(region))
    else localStorage.removeItem(KEY_PREFIX + key)
    setStored({ key, region })
  }
  return { region: stored.key === key ? stored.region : load(key), remember }
}
