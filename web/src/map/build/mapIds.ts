// The names of boxes and the columns they stand in.

import type { Rates } from '../../shared/formatFigures'
import type { Bridge, Guest, Nic, Site } from '../../sites/site'

export const COLUMN_X = { host: 0, bridge: 350, guest: 800 }

export const hostId = (node: string) => `node:${node}`
export const bridgeId = (bridge: Bridge) => `bridge:${bridge.id}`
export const guestId = (guest: Guest) => `guest:${guest.id}`

export function findBridge(site: Site, guest: Guest, nic: Nic | undefined): Bridge | undefined {
  return site.bridges.find((bridge) => bridge.node === guest.node && bridge.name === nic?.bridge)
}

export function addRates(rates: Rates[]): Rates {
  return rates.reduce((sum, one) => ({ download: sum.download + one.download, upload: sum.upload + one.upload }), { download: 0, upload: 0 })
}

export function trafficOf(guests: Guest[]): Rates {
  return addRates(guests.map((guest) => ({ download: guest.downloadBitsPerSecond, upload: guest.uploadBitsPerSecond })))
}
