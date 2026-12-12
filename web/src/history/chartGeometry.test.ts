import { describe, expect, it } from 'vitest'
import { gapSeconds, linePath, niceMax } from './chartGeometry'

const AREA = { width: 100, height: 50 }
const RANGE = { start: 0, end: 1000 }

describe('linePath', () => {
  it('draws nothing without samples', () => {
    expect(linePath([], AREA, RANGE, 1)).toBe('')
  })

  it('puts the highest value on top and time from left to right', () => {
    const path = linePath([{ time: 0, value: 1 }, { time: 200, value: 0 }], AREA, RANGE, 1)
    expect(path).toBe('M0.0,0.0 L20.0,50.0')
  })

  it('keeps a value above the scale inside the chart', () => {
    expect(linePath([{ time: 500, value: 5 }], AREA, RANGE, 1)).toBe('M50.0,0.0')
  })

  it('starts a new line after a gap without measurements', () => {
    const gap = gapSeconds(RANGE)
    const path = linePath([{ time: 0, value: 0.5 }, { time: gap + 10, value: 0.5 }], AREA, RANGE, 1)
    expect(path.match(/M/g)).toHaveLength(2)
  })
})

describe('niceMax', () => {
  it('rounds up to a round number', () => {
    expect(niceMax([0, 3_400_000])).toBe(5_000_000)
    expect(niceMax([120])).toBe(200)
  })

  it('has a scale even when everything is zero', () => {
    expect(niceMax([0, 0])).toBe(1)
  })
})
