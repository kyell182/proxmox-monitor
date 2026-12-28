import { describe, expect, it } from 'vitest'
import { boxTags } from './boxTags'

const box = (tags: string[]) => ({ vlans: [], alwaysOn: false, tags })
const many = Array.from({ length: 12 }, (_, index) => `klas-groep-${index}`)

describe('boxTags', () => {
  it('shows every tag while they fit in two lines', () => {
    const tags = boxTags(box(['ai-scripts', 'no-backup', 'via-monitor']))
    expect([tags.shown.length, tags.hidden, tags.lines]).toEqual([3, 0, 2])
  })

  it('counts what does not fit', () => {
    const tags = boxTags(box(many))
    expect(tags.lines).toBe(2)
    expect(tags.hidden).toBeGreaterThan(0)
    expect(tags.shown.length + tags.hidden).toBe(many.length)
  })
})

it('leaves out a tag that only repeats the VLAN badge, but keeps one that says otherwise', () => {
  const box = { vlans: [{ text: 'VLAN 10', color: 'red' }], alwaysOn: false, tags: ['vlan10', 'vlan20'] }

  expect(boxTags(box).shown.map((tag) => tag.text)).toEqual(['VLAN 10', 'vlan20'])
})
