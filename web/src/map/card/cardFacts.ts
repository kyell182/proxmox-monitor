// Figures worked out for the info cards.

import type { Guest, Site, Storage } from '../../sites/site'

export interface Peer {
  id: string
  name: string
  bitsPerSecond: number
}

/** The guests this one talks with, both directions added up, busiest first. */
export function peersOf(site: Site, guest: Guest): Peer[] {
  const totals = new Map<string, number>()
  for (const flow of site.flows) {
    if (flow.source !== guest.id && flow.target !== guest.id) continue
    const other = flow.source === guest.id ? flow.target : flow.source
    totals.set(other, (totals.get(other) ?? 0) + flow.bitsPerSecond)
  }
  const peers = [...totals].flatMap(([id, bitsPerSecond]) => {
    const name = site.guests.find((entry) => entry.id === id)?.name
    return name ? [{ id, name, bitsPerSecond }] : []
  })
  return peers.sort((a, b) => b.bitsPerSecond - a.bitsPerSecond)
}

/** The storage a server can use: its own, and the shared storage of the site. */
export function storageOf(site: Site, node: string): Storage[] {
  return site.storage.filter((storage) => !storage.id.includes('/') || storage.id.startsWith(`${node}/`))
}
