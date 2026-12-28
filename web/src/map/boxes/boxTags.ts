import { tagColor, tagLabel } from '../../tags/readTags'
import type { VlanBadge } from '../build/vlans'

// What the tags of a box measure, close enough to know when they need another line.
const LINE_WIDTH = 196
const LETTER_WIDTH = 6
const TAG_PADDING = 14
const TAG_SPACE = 4
// A tag such as `vlan10` or `vlan-10`, typed in Proxmox so that the VLAN can be seen there too.
const VLAN_TAG = /^vlan[-_]?(\d+)$/i
/** A box keeps its size: what does not fit in this is counted instead of shown. */
const MOST_LINES = 2

export interface BoxTag {
  text: string
  kind: 'vlan' | 'locked' | 'plain'
  color?: string
}

interface Tagged {
  vlans: VlanBadge[]
  alwaysOn: boolean
  tags: string[]
}

export interface BoxTags {
  shown: BoxTag[]
  hidden: number
  lines: number
}

function linesOf(texts: string[]): number {
  let lines = 1
  let used = 0
  for (const text of texts) {
    const width = Math.min(LINE_WIDTH, text.length * LETTER_WIDTH + TAG_PADDING)
    const isTooWide = used > 0 && used + TAG_SPACE + width > LINE_WIDTH
    if (isTooWide) lines += 1
    used = isTooWide || used === 0 ? width : used + TAG_SPACE + width
  }
  return lines
}

/** Only left out when the card really is on that VLAN; a tag that says otherwise stays, to be noticed. */
function repeatsVlan(tag: string, vlans: VlanBadge[]): boolean {
  const number = VLAN_TAG.exec(tag)?.[1]
  return vlans.some((vlan) => vlan.text === `VLAN ${number}`)
}

function allTags({ vlans, alwaysOn, tags }: Tagged): BoxTag[] {
  return [
    ...vlans.map((vlan) => ({ ...vlan, kind: 'vlan' as const })),
    ...(alwaysOn ? [{ text: '🔒 altijd aan', kind: 'locked' as const, color: tagColor('always-on') }] : []),
    ...tags.filter((tag) => !repeatsVlan(tag, vlans)).map((tag) => ({ text: tagLabel(tag).text, kind: 'plain' as const, color: tagColor(tag) })),
  ]
}

/** The tags a box shows, and how many it leaves out. */
export function boxTags(box: Tagged): BoxTags {
  const all = allTags(box)
  const texts = all.map((tag) => tag.text)
  let count = all.length
  const withRest = () => (count < all.length ? [...texts.slice(0, count), `+${all.length - count}`] : texts)
  while (count > 0 && linesOf(withRest()) > MOST_LINES) count -= 1
  return { shown: all.slice(0, count), hidden: all.length - count, lines: linesOf(withRest()) }
}
