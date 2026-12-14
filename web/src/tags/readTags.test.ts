import { describe, expect, it } from 'vitest'
import type { Guest } from '../sites/site'
import { KNOWN_TAGS } from './catalogue'
import { guestsWith, otherTags, tagColor, tagLabel } from './readTags'

const guest = (name: string, tags: string[], alwaysOn = false) => ({ name, tags, alwaysOn }) as Guest
const known = (tag: string) => KNOWN_TAGS.find((entry) => entry.tag === tag)!

describe('tags', () => {
  it('reads dates and names as words', () => {
    expect(tagLabel('until-2027-01-31').text).toBe('tot 31-01-2027')
    expect(tagLabel('owner-jan').text).toBe('van jan')
    expect(tagLabel('web').text).toBe('web')
  })

  it('finds the guests per tag, also the one kept apart as always on', () => {
    const guests = [guest('db', [], true), guest('web', ['Owner-Jan', 'klas3'])]
    expect(guestsWith(guests, known('always-on')).map((entry) => entry.name)).toEqual(['db'])
    expect(guestsWith(guests, known('owner-naam')).map((entry) => entry.name)).toEqual(['web'])
    expect(otherTags(guests).map(([tag]) => tag)).toEqual(['klas3'])
  })
})

describe('tagColor', () => {
  it('gives tags the monitor knows different colours', () => {
    expect(new Set(KNOWN_TAGS.map((known) => known.color)).size).toBe(KNOWN_TAGS.length)
  })

  it('colours a tag with a name after it like the tag itself', () => {
    expect(tagColor('owner-jan')).toBe(tagColor('owner-an'))
  })

  it('keeps the colour of an own tag', () => {
    expect(tagColor('Web')).toBe(tagColor('web'))
  })
})
