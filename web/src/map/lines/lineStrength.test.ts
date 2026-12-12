import { describe, expect, it } from 'vitest'
import { dotSeconds, lineWidth } from './lineStrength'

describe('line strength', () => {
  it('makes a busier line wider and its dots faster, up to a limit', () => {
    expect(lineWidth(10_000_000)).toBeGreaterThan(lineWidth(500_000))
    expect(dotSeconds(10_000_000)).toBeLessThan(dotSeconds(500_000))
    expect(lineWidth(10_000_000_000)).toBe(lineWidth(100_000_000))
  })

  it('keeps a line without traffic thin', () => {
    expect(lineWidth(0)).toBeLessThan(lineWidth(1))
  })
})
