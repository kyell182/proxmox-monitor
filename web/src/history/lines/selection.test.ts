import { describe, expect, it } from 'vitest'
import { DEFAULT_SLOTS, keepKnown, parseSlots, toggleSlot } from './selection'

describe('the chosen lines', () => {
  it('keep their colour while others are switched off', () => {
    const three = toggleSlot(toggleSlot(DEFAULT_SLOTS, 'a'), 'b')
    const withoutA = toggleSlot(three, 'a')
    expect(withoutA.slice(0, 3)).toEqual(['total', null, 'b'])
    expect(toggleSlot(withoutA, 'c').slice(0, 3)).toEqual(['total', 'c', 'b'])
  })

  it('are never more than six', () => {
    const full = ['a', 'b', 'c', 'd', 'e'].reduce(toggleSlot, DEFAULT_SLOTS)
    expect(toggleSlot(full, 'f')).toEqual(full)
  })

  it('forget what no longer exists or was saved wrongly', () => {
    expect(keepKnown(toggleSlot(DEFAULT_SLOTS, 'gone'), ['total']).slice(0, 2)).toEqual(['total', null])
    expect(parseSlots('{kapot')).toEqual(DEFAULT_SLOTS)
    expect(parseSlots(null)).toEqual(DEFAULT_SLOTS)
  })
})
