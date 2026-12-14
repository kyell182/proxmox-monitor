import { describe, expect, it } from 'vitest'
import { carriers, dotSeconds, lineWidth, pingSeconds } from './lineStrength'

describe('line strength', () => {
  it('makes a busier line wider and its dots faster, up to a limit', () => {
    expect(lineWidth(10_000_000)).toBeGreaterThan(lineWidth(500_000))
    expect(dotSeconds(10_000_000)).toBeLessThan(dotSeconds(500_000))
    expect(lineWidth(1_000_000_000)).toBeGreaterThan(lineWidth(100_000_000))
    expect(pingSeconds(1_000_000_000)).toBeLessThan(pingSeconds(20_000_000))
    expect(lineWidth(100_000_000_000)).toBeGreaterThan(lineWidth(10_000_000_000))
    expect(lineWidth(400_000_000_000)).toBe(lineWidth(100_000_000_000))
  })

  it('keeps a line without traffic thin', () => {
    expect(lineWidth(0)).toBeLessThan(lineWidth(1))
  })

  it('tells a calm connection from a busy one on a quiet network too', () => {
    expect(pingSeconds(2_000)).toBeGreaterThan(1.5 * pingSeconds(200_000))
    expect(carriers(200_000)).toBeGreaterThan(carriers(2_000))
  })

  it('pings when something arrives', () => {
    for (const bits of [2_000, 200_000, 20_000_000, 25_000_000_000]) {
      const arrivals = pingSeconds(bits) / (dotSeconds(bits) / carriers(bits))
      expect(arrivals).toBeCloseTo(Math.round(arrivals))
    }
  })
})
