import { describe, expect, it } from 'vitest'
import { lineOpacity, carriers, dotSeconds, level, lineWidth, pingSeconds, referenceRate } from './lineStrength'

describe('line strength', () => {
  it('measures a line against the busiest one', () => {
    const reference = referenceRate([2_000, 4_000_000_000])
    expect(level(4_000_000_000, reference)).toBe(1)
    expect(level(40_000_000, reference)).toBeCloseTo(1 / 3)
    expect(level(2_000, reference)).toBe(0)
  })

  it('does not call the busiest line of a quiet network busy', () => {
    expect(level(20_000, referenceRate([20_000]))).toBeLessThan(0.5)
  })

  it('makes a busier line wider and faster, with more on it and more pings', () => {
    expect(lineWidth(0.9)).toBeGreaterThan(lineWidth(0.3))
    expect(dotSeconds(0.9)).toBeLessThan(dotSeconds(0.3))
    expect(carriers(0.9)).toBeGreaterThan(carriers(0.3))
    expect(pingSeconds(0.9)).toBeLessThan(pingSeconds(0.3) / 2)
  })

  it('pings when something arrives', () => {
    for (const busy of [0, 0.2, 0.55, 1]) {
      const arrivals = pingSeconds(busy) / (dotSeconds(busy) / carriers(busy))
      expect(arrivals).toBeCloseTo(Math.round(arrivals))
    }
  })
})

describe('line opacity', () => {
  it('lets the movement under a line through', () => {
    for (const isVlan of [false, true]) {
      const still = lineOpacity({ isVlan, isActive: true, isMoving: false })
      expect(lineOpacity({ isVlan, isActive: true, isMoving: true })).toBeLessThan(still)
    }
  })
})
