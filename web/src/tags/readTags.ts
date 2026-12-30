// What a tag is called on screen and which colour it gets.

import type { Guest } from '../sites/site'
import { KNOWN_TAGS, type KnownTag } from './catalogue'

export interface TagLabel {
  tag: string
  text: string
}

// For tags of the person's own: each name always gets the same one.
const OWN_COLORS = ['#06b6d4', '#a855f7', '#eab308', '#3b82f6', '#10b981', '#f43f5e', '#c026d3', '#65a30d']
const DATE = /^(\d{4})-(\d{2})-(\d{2})$/

function matches(known: KnownTag, tag: string): boolean {
  return known.prefix ? tag.startsWith(known.prefix) && tag.length > known.prefix.length : tag === known.tag
}

const find = (tag: string) => KNOWN_TAGS.find((known) => matches(known, tag.toLowerCase()))

/** What a tag reads like next to a machine: `owner-jan` is `van jan`, an unknown tag stays as typed. */
export function tagLabel(tag: string): TagLabel {
  const known = find(tag)
  if (!known) return { tag, text: tag }
  const rest = known.prefix ? tag.slice(known.prefix.length) : ''
  const value = rest.replace(DATE, '$3-$2-$1')
  return { tag, text: value ? `${known.label} ${value}` : known.label }
}

export function tagColor(tag: string): string {
  const known = find(tag)
  if (known) return known.color
  const sum = [...tag.toLowerCase()].reduce((total, letter) => total * 31 + letter.charCodeAt(0), 0)
  return OWN_COLORS[sum % OWN_COLORS.length]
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
