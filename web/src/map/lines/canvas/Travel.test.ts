import { describe, expect, it } from 'vitest'
import { dotSeconds } from '../lineStrength'
import type { Stream } from '../motions/motion'
import { Travel } from './Travel'

const stream = (level: number): Stream => ({ color: 'red', bitsPerSecond: 1, level, isBack: false })

describe('Travel', () => {
  it('goes on from where it was when the traffic changes', () => {
    const travel = new Travel()
    travel.move('line', stream(0.5), 600)
    const before = travel.move('line', stream(0.5), 600.016).trips

    const after = travel.move('line', stream(0.6), 600.032).trips

    expect(after - before).toBeGreaterThan(0)
    expect(after - before).toBeLessThan(0.02)
  })

  it('takes on new traffic gradually', () => {
    const travel = new Travel()
    travel.move('line', stream(0), 0)

    const soon = travel.move('line', stream(1), 0.1).level
    const later = travel.move('line', stream(1), 5).level

    expect(soon).toBeGreaterThan(0)
    expect(soon).toBeLessThan(0.5)
    expect(later).toBeCloseTo(1, 2)
  })

  it('keeps the pace of the traffic once it has settled', () => {
    const travel = new Travel()
    travel.move('line', stream(1), 0)

    expect(travel.move('line', stream(1), dotSeconds(1)).trips).toBeCloseTo(1)
  })
})
