import type { Guest } from '../../sites/site'
import { boxTags } from '../boxes/boxTags'
import { ROW_GAP } from './spread'
import { vlanBadges } from './vlans'

const TAG_LINE_HEIGHT = 20

const tagLines = (guest: Guest) => boxTags({ ...guest, vlans: vlanBadges(guest.nics) }).lines

/** The room every row of guests takes: more when one of them needs a second line of tags. */
export function rowGap(guests: Guest[]): number {
  const most = Math.max(1, ...guests.map(tagLines))
  return ROW_GAP + (most - 1) * TAG_LINE_HEIGHT
}
