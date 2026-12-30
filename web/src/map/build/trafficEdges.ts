// The lines of the network, with what goes over them.

import type { Rates } from '../../shared/formatFigures'
import type { Guest, Site } from '../../sites/site'
import type { MapEdge } from '../mapTypes'
import type { GuestGroup } from './groups'
import { addRates, bridgeId, findBridge, guestId, hostId, trafficOf } from './mapIds'

type Carries = { vlan: number | null; isTrunk?: boolean }

function line(source: string, target: string, id: string, rates: Rates | null, { vlan, isTrunk }: Carries): MapEdge {
  const bitsPerSecond = rates && rates.download + rates.upload
  return { id, source, target, type: 'traffic', data: { bitsPerSecond, rates, vlan, isTrunk, isActive: (bitsPerSecond ?? 0) > 0 } }
}

export function guestEdges(site: Site, guest: Guest): MapEdge[] {
  return guest.nics.flatMap((nic, index) => {
    const bridge = findBridge(site, guest, nic)
    if (!bridge) return []
    // Only the total of a guest is known, so it goes on its first card.
    const rates = index === 0 ? trafficOf([guest]) : null
    const id = `${guestId(guest)}>${bridgeId(bridge)}#${index}`
    return [line(bridgeId(bridge), guestId(guest), id, rates, { vlan: nic.vlan, isTrunk: Boolean(nic.trunks) })]
  })
}

export function groupEdges(groups: GuestGroup[]): MapEdge[] {
  return groups.flatMap((group) => {
    if (!group.bridge) return []
    return [line(bridgeId(group.bridge), group.id, `${group.id}>line`, trafficOf(group.guests), group)]
  })
}

export function uplinkEdges(site: Site, lines: MapEdge[]): MapEdge[] {
  return site.bridges.map((bridge) => {
    const load = addRates(lines.filter((edge) => edge.source === bridgeId(bridge)).flatMap((edge) => edge.data?.rates ?? []))
    return line(hostId(bridge.node), bridgeId(bridge), `${hostId(bridge.node)}>${bridgeId(bridge)}`, load, { vlan: null })
  })
}
