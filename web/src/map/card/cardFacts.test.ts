import { describe, expect, it } from 'vitest'
import { SAMPLE_SITES } from '../../sites/sampleSites'
import type { Site } from '../../sites/site'
import { peersOf, storageOf } from './cardFacts'

const homelab = SAMPLE_SITES.find((site) => site.id === 'homelab') as Site

describe('peersOf', () => {
  it('adds up both directions and names the other guest', () => {
    const talking = { ...homelab, flows: [{ source: 'h1', target: 'h3', bitsPerSecond: 100 }, { source: 'h3', target: 'h1', bitsPerSecond: 50 }] }
    expect(peersOf(talking, homelab.guests[0])).toEqual([{ id: 'h3', name: 'gezinsbord', bitsPerSecond: 150 }])
  })
})

describe('storageOf', () => {
  it('has the own and the shared storage, not that of another server', () => {
    const store = (id: string) => ({ id, name: id, usedBytes: 1, totalBytes: 2 })
    const site = { ...homelab, storage: [store('pve1/local'), store('pve2/local'), store('ceph')] }
    expect(storageOf(site, 'pve1').map((entry) => entry.id)).toEqual(['pve1/local', 'ceph'])
  })
})
