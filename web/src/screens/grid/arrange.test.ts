import { describe, expect, it } from 'vitest'
import { SAMPLE_SITES } from '../../sites/sampleSites'
import type { ScreenSettings } from '../screen'
import { arrange, freeSpot, newBlock } from './arrange'
import { chosenGuests, visibleSites } from './blocks'

const screen: ScreenSettings = { name: 'Gang', panels: ['attention', 'servers', 'guests'], siteIds: ['home'], rotateSeconds: 0, zoomPercent: 125, theme: 'dark', palette: 'default' }
const site = SAMPLE_SITES[0]

describe('arranging a screen', () => {
  it('starts from what the screen shows, with a long list on a page of its own', () => {
    const pages = arrange({ ...screen, siteIds: [site.id] }, SAMPLE_SITES)
    expect(pages.map((page) => page.blocks.map((block) => block.kind))).toEqual([['attention', 'servers'], ['guests']])
    expect(pages[1].blocks[0]).toMatchObject({ w: 96, h: 48, siteId: site.id })
  })

  it('finds a free spot and says when there is none', () => {
    const half = newBlock('clock', { x: 0, y: 0, w: 48, h: 48 })
    expect(freeSpot([half])).toEqual({ x: 48, y: 0, w: 48, h: 24 })
    expect(freeSpot([newBlock('map', { x: 0, y: 0, w: 96, h: 48 })])).toBeNull()
  })

  it('shows the picked machines and those with a chosen tag', () => {
    const [first, second] = site.guests
    const chosen = chosenGuests({ ...site, guests: [first, { ...second, tags: ['klas3'] }] }, { guestIds: [], guestTags: ['klas3'] })
    expect(chosen.map((guest) => guest.id)).toEqual([second.id])
    expect(chosenGuests(site, { guestIds: [], guestTags: [] })).toHaveLength(site.guests.length)
  })

  it('reads only the locations of its blocks', () => {
    const block = newBlock('servers', { x: 0, y: 0, w: 48, h: 24 }, site.id)
    expect(visibleSites({ ...screen, pages: [{ columns: 96, blocks: [block] }] }, SAMPLE_SITES).map((entry) => entry.id)).toEqual([site.id])
  })
})
