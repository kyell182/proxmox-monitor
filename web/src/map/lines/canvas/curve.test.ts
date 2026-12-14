import { describe, expect, it } from 'vitest'
import { curveOf, lengthOf, pointAt } from './curve'

const straight = curveOf('M0,0 C 30,0 70,0 100,0')

describe('curve', () => {
  it('walks along the path by distance', () => {
    expect(lengthOf(straight)).toBeCloseTo(100)
    expect(pointAt(straight, 0).x).toBeCloseTo(0)
    expect(pointAt(straight, 0.5).x).toBeCloseTo(50, 0)
    expect(pointAt(straight, 1).x).toBeCloseTo(100)
  })

  it('reads negative places and tells the direction', () => {
    const up = curveOf('M-5,10 C -5,0 -5,-10 -5,-20')
    expect(pointAt(up, 1).y).toBeCloseTo(-20)
    expect(pointAt(up, 0.5).angle).toBeCloseTo(-Math.PI / 2)
  })
})
