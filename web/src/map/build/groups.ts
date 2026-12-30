// Sorts guests into groups by VLAN or tag.

import type { Bridge, Guest, Site } from '../../sites/site'
import { TRUNK_COLOR, vlanColor } from '../lines/vlanColor'
import { bridgeId, findBridge } from './mapIds'
import type { GroupBy } from './mapView'
import { trunkList } from './vlans'

export interface GuestGroup {
  id: string
  bridge: Bridge | undefined
  title: string
  color: string
  vlan: number | null
  isTrunk: boolean
  guests: Guest[]
}

type Kind = Pick<GuestGroup, 'title' | 'color' | 'vlan' | 'isTrunk'>

function vlanKind(guest: Guest): Kind {
  if (trunkList(guest.nics)) return { title: 'Trunk', color: TRUNK_COLOR, vlan: null, isTrunk: true }
  const vlan = guest.nics[0]?.vlan ?? null
  return { title: vlan === null ? 'Zonder VLAN' : `VLAN ${vlan}`, color: vlanColor(vlan), vlan, isTrunk: false }
}

/** A guest with more tags is shown once, under the first in the alphabet. */
function tagKind(guest: Guest): Kind {
  const tag = [...guest.tags].sort()[0]
  return { title: tag ?? 'Zonder tag', color: tag ? 'var(--accent)' : 'var(--neutral-line)', vlan: null, isTrunk: false }
}

/** Guests that belong together and hang on the same bridge. The first network card decides. */
export function groupGuests(site: Site, guests: Guest[], groupBy: Exclude<GroupBy, 'none'>): GuestGroup[] {
  const groups = new Map<string, GuestGroup>()
  for (const guest of guests) {
    const bridge = findBridge(site, guest, guest.nics[0])
    const kind = groupBy === 'vlan' ? vlanKind(guest) : tagKind(guest)
    const id = `group:${bridge ? bridgeId(bridge) : guest.node}:${kind.title}`
    const group = groups.get(id) ?? { id, bridge, ...kind, guests: [] }
    group.guests.push(guest)
    groups.set(id, group)
  }
  return [...groups.values()].sort((a, b) => a.id.localeCompare(b.id))
}
