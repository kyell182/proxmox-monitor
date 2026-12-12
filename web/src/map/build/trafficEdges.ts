import type { Guest, Site } from '../../sites/site'
import type { MapEdge } from '../mapTypes'
import type { GuestGroup } from './groups'
import { bridgeId, findBridge, guestId, hostId, totalTraffic } from './mapIds'

type Carries = { vlan: number | null; isTrunk?: boolean }

function line(source: string, target: string, id: string, bitsPerSecond: number | null, { vlan, isTrunk }: Carries): MapEdge {
  return { id, source, target, type: 'traffic', data: { bitsPerSecond, vlan, isTrunk, isActive: (bitsPerSecond ?? 0) > 0 } }
}

export function guestEdges(site: Site, guest: Guest): MapEdge[] {
  return guest.nics.flatMap((nic, index) => {
    const bridge = findBridge(site, guest, nic)
    if (!bridge) return []
    // Only the total of a guest is known, so it goes on its first card.
    const bitsPerSecond = index === 0 ? totalTraffic(guest) : null
    const id = `${guestId(guest)}>${bridgeId(bridge)}#${index}`
    return [line(bridgeId(bridge), guestId(guest), id, bitsPerSecond, { vlan: nic.vlan, isTrunk: Boolean(nic.trunks) })]
  })
}

export function groupEdges(groups: GuestGroup[]): MapEdge[] {
  return groups.flatMap((group) => {
    if (!group.bridge) return []
    const sum = group.guests.reduce((total, guest) => total + totalTraffic(guest), 0)
    return [line(bridgeId(group.bridge), group.id, `${group.id}>line`, sum, group)]
  })
}

export function uplinkEdges(site: Site, lines: MapEdge[]): MapEdge[] {
  return site.bridges.map((bridge) => {
    const load = lines.filter((edge) => edge.source === bridgeId(bridge)).reduce((sum, edge) => sum + (edge.data?.bitsPerSecond ?? 0), 0)
    return line(hostId(bridge.node), bridgeId(bridge), `${hostId(bridge.node)}>${bridgeId(bridge)}`, load, { vlan: null })
  })
}
