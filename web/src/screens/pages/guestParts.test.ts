import { describe, expect, it } from 'vitest'
import type { Guest, Site } from '../../sites/site'
import { inParts, mapParts, rowsPerScreen } from './guestParts'

const guest = (id: string, vlan: number) => ({ id, name: id, node: 'pve1', nics: [{ bridge: 'vmbr0', vlan, ip: null }] }) as Guest

describe('splitting a screen into parts', () => {
  it('fits fewer rows on a more enlarged screen, but never too few', () => {
    expect(rowsPerScreen(1080, 100)).toBeGreaterThan(rowsPerScreen(1080, 150))
    expect(rowsPerScreen(300, 200)).toBe(4)
  })

  it('cuts a list into parts and keeps an empty list as one part', () => {
    expect(inParts([1, 2, 3], 2)).toEqual([[1, 2], [3]])
    expect(inParts([], 2)).toEqual([[]])
  })

  it('keeps the machines of one network together on the map', () => {
    const guests = Array.from({ length: 20 }, (_, index) => guest(`g${index + 10}`, index % 2 ? 20 : 10))
    const [first, second] = mapParts({ guests } as Site)
    expect(first).toHaveLength(16)
    expect(first.slice(0, 10).every((id) => Number(id.slice(1)) % 2 === 0)).toBe(true)
    expect(second).toHaveLength(4)
  })
})
