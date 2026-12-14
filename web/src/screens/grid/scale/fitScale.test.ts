import { describe, expect, it } from 'vitest'
import { canvasSize } from '../canvas'
import { designScale, largestFit } from './fitScale'

describe('fitting a block', () => {
  it('takes the largest scale at which the content fits', () => {
    expect(largestFit((scale) => scale <= 1.3)).toBeCloseTo(1.3, 1)
    expect(largestFit(() => true)).toBe(3)
  })

  it('never goes over a chosen size', () => {
    expect(largestFit(() => true, 1.25)).toBe(1.25)
  })

  it('follows the tightest side for content that stretches', () => {
    expect(designScale({ width: 1240, height: 340 }, { width: 620, height: 340 })).toBe(1)
    expect(canvasSize('1080x1920')).toEqual({ width: 1080, height: 1920 })
  })
})
