import { describe, expect, it } from 'vitest'
import type { Guest } from '../sites/site'
import { sortGuests } from './sortGuests'

const guest = (name: string, memory: number, status: Guest['status'] = 'running') =>
  ({ id: name, name, memory, status, disk: 0 }) as Guest

const GUESTS = [guest('app-10', 0.2), guest('app-2', 0.9), guest('uit', 0, 'stopped')]

const names = (guests: Guest[]) => guests.map((one) => one.name)

describe('sortGuests', () => {
  it('keeps the order of the server until a column is chosen', () => {
    expect(sortGuests(GUESTS, null)).toBe(GUESTS)
  })

  it('sorts names as people count', () => {
    expect(names(sortGuests(GUESTS, { column: 'name', isReversed: false }))).toEqual(['app-2', 'app-10', 'uit'])
  })

  it('puts the highest first and what is not measured last, also turned around', () => {
    expect(names(sortGuests(GUESTS, { column: 'memory', isReversed: false }))).toEqual(['app-2', 'app-10', 'uit'])
    expect(names(sortGuests(GUESTS, { column: 'memory', isReversed: true }))).toEqual(['app-10', 'app-2', 'uit'])
  })
})
