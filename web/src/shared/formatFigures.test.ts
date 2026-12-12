import { describe, expect, it } from 'vitest'
import { formatPercentPrecise } from './formatFigures'

describe('formatPercentPrecise', () => {
  it('shows a decimal for quiet values', () => {
    expect(formatPercentPrecise(0.025)).toBe('2,5%')
    expect(formatPercentPrecise(0.006)).toBe('0,6%')
    expect(formatPercentPrecise(0)).toBe('0,0%')
  })

  it('shows whole percents from ten percent', () => {
    expect(formatPercentPrecise(0.55)).toBe('55%')
  })
})
