export type Positions = Record<string, { x: number; y: number }>

const KEY_PREFIX = 'proxmox-monitor:map:'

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
