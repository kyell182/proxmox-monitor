import type { Flow, Guest } from '../../sites/site'
import type { MapEdge } from '../mapTypes'

/** One line per pair of guests on the map, whichever way the traffic goes. */
export function flowEdges(flows: Flow[], guests: Guest[]): MapEdge[] {
  const shown = new Set(guests.map((guest) => guest.id))
  const pairs = new Map<string, { ends: [string, string]; bitsPerSecond: number }>()
  for (const flow of flows.filter((entry) => shown.has(entry.source) && shown.has(entry.target))) {
    const ends = [flow.source, flow.target].sort() as [string, string]
    const total = (pairs.get(ends.join('~'))?.bitsPerSecond ?? 0) + flow.bitsPerSecond
    pairs.set(ends.join('~'), { ends, bitsPerSecond: total })
  }
  return [...pairs].map(([key, { ends, bitsPerSecond }]) => ({
    id: `flow:${key}`,
    source: `guest:${ends[0]}`,
    target: `guest:${ends[1]}`,
    sourceHandle: 'flow-out',
    targetHandle: 'flow-in',
    type: 'flow',
    // Behind the boxes, so a bow never covers what it passes.
    zIndex: -10,
    data: { bitsPerSecond, vlan: null, isActive: bitsPerSecond > 0 },
  }))
}
