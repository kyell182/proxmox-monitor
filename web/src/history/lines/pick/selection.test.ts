import { describe, expect, it } from 'vitest'
import { DEFAULT_SLOTS, keepKnown, parseSlots, setSlots, toggleSlot } from './selection'

describe('the chosen lines', () => {
  it('keep their colour while others are switched off', () => {
    const three = toggleSlot(toggleSlot(DEFAULT_SLOTS, 'a'), 'b')
    const withoutA = toggleSlot(three, 'a')
    expect(withoutA).toEqual(['total', null, null, 'b'])
    expect(toggleSlot(withoutA, 'c')).toEqual(['total', null, 'c', 'b'])
  })

  it('give the total and the figure next to it a colour of their own', () => {
    const chosen = ['extra', 'a', 'total'].reduce(toggleSlot, [] as (string | null)[])
    expect(chosen).toEqual(['total', 'extra', 'a'])
  })

  it('can be as many as wanted, and switched together', () => {
    const many = Array.from({ length: 30 }, (_, index) => `lxc/${index}`)
    const all = setSlots(DEFAULT_SLOTS, many, true)
    expect(all.filter(Boolean)).toHaveLength(31)
    expect(setSlots(all, many, true)).toEqual(all)
    expect(setSlots(all, many, false).filter(Boolean)).toEqual(['total'])
    expect(parseSlots(JSON.stringify(all))).toEqual(all)
  })

  it('forget what no longer exists or was saved wrongly', () => {
    expect(keepKnown(toggleSlot(DEFAULT_SLOTS, 'gone'), ['total']).slice(0, 2)).toEqual(['total', null])
    expect(parseSlots('{kapot')).toEqual(DEFAULT_SLOTS)
    expect(parseSlots(null)).toEqual(DEFAULT_SLOTS)
  })
})
