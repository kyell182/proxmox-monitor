import { describe, expect, it } from 'vitest'
import { parseVlans } from './vlans'

describe('parseVlans', () => {
  it('reads numbers split by commas or spaces', () => {
    expect(parseVlans(' 0, 10 20 ')).toEqual([0, 10, 20])
    expect(parseVlans('')).toEqual([])
  })

  it('refuses what is no VLAN', () => {
    expect(parseVlans('10, beheer')).toBeNull()
    expect(parseVlans('4095')).toBeNull()
    expect(parseVlans('-1')).toBeNull()
  })
})
