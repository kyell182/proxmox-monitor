import type { Guest } from '../sites/site'
import { KNOWN_TAGS, type KnownTag } from './catalogue'

export type TagTone = 'plain' | 'accent' | 'warn'

export interface TagLabel {
  tag: string
  text: string
  tone: TagTone
}

const TONES: Record<string, TagTone> = { important: 'accent', maintenance: 'warn', internet: 'warn' }
const DATE = /^(\d{4})-(\d{2})-(\d{2})$/

function matches(known: KnownTag, tag: string): boolean {
  return known.prefix ? tag.startsWith(known.prefix) && tag.length > known.prefix.length : tag === known.tag
}

const find = (tag: string) => KNOWN_TAGS.find((known) => matches(known, tag.toLowerCase()))

/** What a tag reads like next to a machine: `owner-jan` is `van jan`, an unknown tag stays as typed. */
export function tagLabel(tag: string): TagLabel {
  const known = find(tag)
  if (!known) return { tag, text: tag, tone: 'plain' }
  const rest = known.prefix ? tag.slice(known.prefix.length) : ''
  const value = rest.replace(DATE, '$3-$2-$1')
  return { tag, text: value ? `${known.label} ${value}` : known.label, tone: TONES[known.tag] ?? 'plain' }
}

/** The tags of a guest; `always-on` is kept apart by the server and added again. */
export function tagsOf(guest: Pick<Guest, 'tags' | 'alwaysOn'>): string[] {
  return guest.alwaysOn ? ['always-on', ...guest.tags] : guest.tags
}

export function guestsWith(guests: Guest[], known: KnownTag): Guest[] {
  return guests.filter((guest) => tagsOf(guest).some((tag) => matches(known, tag.toLowerCase())))
}

/** Tags the monitor does nothing special with, each with the guests that have it. */
export function otherTags(guests: Guest[]): [string, Guest[]][] {
  const found = new Map<string, Guest[]>()
  for (const guest of guests) {
    for (const tag of guest.tags.filter((tag) => !find(tag))) found.set(tag, [...(found.get(tag) ?? []), guest])
  }
  return [...found].sort(([first], [second]) => first.localeCompare(second))
}
