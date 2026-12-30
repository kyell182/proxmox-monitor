// The boxes of the guests.

import type { Guest } from '../../sites/site'
import type { Problems } from '../boxes/boxProblems'
import type { GuestData, MapNode } from '../mapTypes'
import { COLUMN_X, guestId, trafficOf } from './mapIds'
import { rowGap } from './rowGap'
import { vlanBadges } from './vlans'

function guestData(guest: Guest, problems: Problems): GuestData {
  return {
    name: guest.name,
    kind: guest.kind,
    status: guest.status,
    alwaysOn: guest.alwaysOn,
    cpu: guest.cpu,
    memory: guest.memory,
    ip: guest.nics.find((nic) => nic.ip)?.ip ?? null,
    tags: guest.tags,
    traffic: null,
    vlans: vlanBadges(guest.nics),
    problem: problems.guest(guest.id),
  }
}

/** Every guest in one column, each with a line of its own. */
export function looseGuests(guests: Guest[], problems: Problems): MapNode[] {
  const gap = rowGap(guests)
  return guests.map((guest, row) => ({
    id: guestId(guest),
    type: 'guest',
    position: { x: COLUMN_X.guest, y: row * gap },
    data: guestData(guest, problems),
  }))
}

/** A guest inside a group: it has no line of its own, so the box tells its traffic. */
export function groupedGuest(guest: Guest, problems: Problems, parentId: string, position: { x: number; y: number }): MapNode {
  const traffic = guest.status === 'running' ? trafficOf([guest]) : null
  return { id: guestId(guest), type: 'guest', parentId, position, draggable: false, data: { ...guestData(guest, problems), traffic } }
}
