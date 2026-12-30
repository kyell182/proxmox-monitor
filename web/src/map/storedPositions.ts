// Where boxes were dragged to, per location and grouping.

export type Positions = Record<string, { x: number; y: number }>

// Counted up when the columns of the map move, so old places do not mix with the new ones.
const KEY_PREFIX = 'proxmox-monitor:map2:'

/** Each way of grouping has its own layout. */
export function layoutKey(siteId: string, groupBy: string): string {
  return groupBy === 'none' ? siteId : `${siteId}:${groupBy}`
}

export function loadPositions(siteId: string): Positions {
  try {
    return JSON.parse(localStorage.getItem(KEY_PREFIX + siteId) ?? '{}') as Positions
  } catch {
    return {}
  }
}

export function savePositions(siteId: string, positions: Positions): void {
  try {
    localStorage.setItem(KEY_PREFIX + siteId, JSON.stringify(positions))
  } catch {
    // Full or blocked storage only costs the remembered positions.
  }
}

export function forgetPositions(siteId: string): void {
  localStorage.removeItem(KEY_PREFIX + siteId)
}
