// How much room a box needs below it.

import type { Guest } from '../../sites/site'
import { boxTags } from '../boxes/boxTags'
import { ROW_GAP } from './spread'
import { vlanBadges } from './vlans'

const TAG_LINE_HEIGHT = 20
const CHIP_LINE_HEIGHT = 22

const tagLines = (guest: Guest) => boxTags({ ...guest, vlans: vlanBadges(guest.nics) }).lines

/** With traffic on the box, an address no longer fits beside it and takes a line of its own. */
const hasExtraChipLine = (guest: Guest) => guest.status === 'running' && guest.nics.some((nic) => nic.ip)

function extraHeight(guest: Guest, showsTraffic: boolean): number {
  const tags = Math.max(0, tagLines(guest) - 1) * TAG_LINE_HEIGHT
  const chips = showsTraffic && hasExtraChipLine(guest) ? CHIP_LINE_HEIGHT : 0
  return tags + chips
}

/** The room every row of guests takes: the usual room, or what the tallest box needs. */
export function rowGap(guests: Guest[], { showsTraffic = false } = {}): number {
  return ROW_GAP + Math.max(0, ...guests.map((guest) => extraHeight(guest, showsTraffic)))
}
