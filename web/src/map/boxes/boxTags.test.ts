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
