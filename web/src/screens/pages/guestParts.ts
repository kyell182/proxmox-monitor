import type { Guest, Site } from '../../sites/site'

/** One map holds this many machines and stays readable from across a room. */
export const MACHINES_PER_MAP = 16

const ABOVE_THE_ROWS = 140
const ROW_HEIGHT = 64
const FEWEST_ROWS = 4

/** How many rows of a table fit a screen of this height without scrolling. */
export function rowsPerScreen(height: number, zoomPercent: number): number {
  const room = (height * 100) / zoomPercent - ABOVE_THE_ROWS
  return Math.max(FEWEST_ROWS, Math.floor(room / ROW_HEIGHT))
}

export function inParts<Item>(items: Item[], size: number): Item[][] {
  const count = Math.max(1, Math.ceil(items.length / size))
  return Array.from({ length: count }, (_, part) => items.slice(part * size, (part + 1) * size))
}

function network(guest: Guest): string {
  const card = guest.nics[0]
  return `${guest.node}:${card?.bridge ?? ''}:${String(card?.vlan ?? '').padStart(4, '0')}`
}

/** The ids of the machines on each map. Machines of one network stay next to each other. */
export function mapParts(site: Site): string[][] {
  const sorted = [...site.guests].sort((a, b) => network(a).localeCompare(network(b)) || a.name.localeCompare(b.name))
  return inParts(sorted.map((guest) => guest.id), MACHINES_PER_MAP)
}
