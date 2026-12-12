import { describe, expect, it } from 'vitest'
import { nearestSample, summarize } from './chartStats'

const SAMPLES = [{ time: 0, value: 1 }, { time: 60, value: 5 }, { time: 120, value: 3 }]

describe('summarize', () => {
  it('gives the latest, average and peak', () => {
    expect(summarize(SAMPLES)).toEqual({ latest: 3, average: 3, peak: 5 })
  })

  it('gives nothing for no samples', () => {
    expect(summarize([])).toBeNull()
  })
})

describe('nearestSample', () => {
  it('finds the sample closest in time', () => {
    expect(nearestSample(SAMPLES, 70).value).toBe(5)
    expect(nearestSample(SAMPLES, 100).value).toBe(3)
  })
})
