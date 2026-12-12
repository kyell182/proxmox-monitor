import { describe, expect, it } from 'vitest'
import { GRID_FRACTIONS } from './chartGeometry'
import { timeTicks } from './chartTicks'

describe('timeTicks', () => {
  it('spreads five labels from oldest to now', () => {
    const ticks = timeTicks(0, 3600, 'hour')
    expect(ticks.map((tick) => tick.fraction)).toEqual([0, 0.25, 0.5, 0.75, 1])
    expect(ticks.every((tick) => tick.label.length > 0)).toBe(true)
  })

  it('uses the same places as the grid lines', () => {
    expect(timeTicks(0, 3600, 'hour').map((tick) => tick.fraction)).toEqual(GRID_FRACTIONS)
  })

  it('labels a year by month and a day by clock time', () => {
    expect(timeTicks(0, 86_400, 'day')[1].label).toMatch(/\d{2}:\d{2}/)
    expect(timeTicks(0, 31_536_000, 'year')[1].label).toMatch(/\d{2}/)
  })
})
