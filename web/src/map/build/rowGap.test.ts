import { describe, expect, it } from 'vitest'
import type { Guest } from '../../sites/site'
import { rowGap } from './rowGap'
import { ROW_GAP } from './spread'

const guest = (tags: string[], alwaysOn = false): Guest => ({ tags, alwaysOn, nics: [] }) as unknown as Guest

describe('rowGap', () => {
  it('keeps the usual room while the tags fit on one line', () => {
    expect(rowGap([guest(['ai-scripts', 'no-backup'])])).toBe(ROW_GAP)
  })

  it('makes room for a second line of tags', () => {
    expect(rowGap([guest([]), guest(['ai-scripts', 'no-backup', 'via-monitor'])])).toBeGreaterThan(ROW_GAP)
  })

  it('makes room for an address under the traffic of a box in a group', () => {
    const addressed = { ...guest([]), status: 'running', nics: [{ bridge: 'vmbr0', vlan: null, ip: '10.0.0.5' }] } as Guest

    expect(rowGap([addressed])).toBe(ROW_GAP)
    expect(rowGap([addressed], { showsTraffic: true })).toBeGreaterThan(ROW_GAP)
  })

  it('works without guests', () => {
    expect(rowGap([])).toBe(ROW_GAP)
  })
})
