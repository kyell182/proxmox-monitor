// Searching on the map.

import type { MapNode } from '../mapTypes'

function words(node: MapNode): string[] {
  const data = node.data as { name?: string; tags?: string[]; ip?: string | null }
  return [data.name, data.ip, ...(data.tags ?? [])].filter((word): word is string => Boolean(word))
}

/** The boxes whose name, address or tag contains what was typed. */
export function findMatches(nodes: MapNode[], query: string): string[] {
  const wanted = query.trim().toLowerCase()
  if (!wanted) return []
  return nodes.filter((node) => words(node).some((word) => word.toLowerCase().includes(wanted))).map((node) => node.id)
}
