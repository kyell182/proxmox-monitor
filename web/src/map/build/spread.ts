/** Room one box of a column takes, with the space under it. */
export const ROW_GAP = 140

export interface Placement {
  id: string
  wantedY: number
  /** For boxes that are taller than the usual one. */
  height?: number
}

/** Puts items as close to their wanted height as possible, without letting them overlap. */
export function spread(items: Placement[]): Map<string, number> {
  const placed = new Map<string, number>()
  let floor = -Infinity
  for (const item of [...items].sort((a, b) => a.wantedY - b.wantedY)) {
    const y = Math.max(item.wantedY, floor)
    placed.set(item.id, y)
    floor = y + (item.height ?? ROW_GAP)
  }
  return placed
}

export function average(values: number[], fallback: number): number {
  return values.length ? values.reduce((sum, value) => sum + value, 0) / values.length : fallback
}
