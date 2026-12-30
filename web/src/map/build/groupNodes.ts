// Sizes and places of grouped guests.

import type { Problems } from '../boxes/boxProblems'
import type { MapNode } from '../mapTypes'
import { groupedGuest } from './guestNodes'
import type { GuestGroup } from './groups'
import { COLUMN_X, trafficOf } from './mapIds'
import { rowGap } from './rowGap'
import { ROW_GAP } from './spread'

const GUEST_WIDTH = 220
const PADDING = 16
const HEADER = 40
const BETWEEN_GROUPS = 32
const MOST_COLUMNS = 4
// The title with the traffic of the group has to fit, also above a single guest.
const LEAST_WIDTH = 340

function sizeOf({ guests }: GuestGroup) {
  const count = guests.length
  const gap = rowGap(guests, { showsTraffic: true })
  // As wide as allowed first: a screen is wider than high, and a low map stays readable.
  const columns = Math.min(MOST_COLUMNS, count)
  const width = Math.max(LEAST_WIDTH, columns * (GUEST_WIDTH + PADDING) + PADDING)
  return { columns, width, gap, height: HEADER + Math.ceil(count / columns) * gap }
}

function groupBox(group: GuestGroup, y: number, problems: Problems): MapNode[] {
  const { columns, width, height, gap } = sizeOf(group)
  const box: MapNode = {
    id: group.id,
    type: 'guestGroup',
    position: { x: COLUMN_X.guest, y },
    style: { width, height },
    data: { title: group.title, color: group.color, guestCount: group.guests.length, traffic: trafficOf(group.guests) },
  }
  const members = group.guests.map((guest, index) => {
    const position = { x: PADDING + (index % columns) * (GUEST_WIDTH + PADDING), y: HEADER + Math.floor(index / columns) * gap }
    return groupedGuest(guest, problems, group.id, position)
  })
  return [box, ...members]
}

/** The groups under each other, each with its guests in a small grid. */
export function groupNodes(groups: GuestGroup[], problems: Problems): MapNode[] {
  let y = 0
  return groups.flatMap((group) => {
    const nodes = groupBox(group, y, problems)
    y += sizeOf(group).height + BETWEEN_GROUPS
    return nodes
  })
}

/** The height at which a box beside this group lines up with its middle. */
export function middleOfGroup(node: MapNode): number {
  return node.position.y + (Number(node.style?.height ?? 0) - ROW_GAP) / 2
}
