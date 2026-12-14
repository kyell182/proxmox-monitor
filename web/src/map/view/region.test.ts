import { describe, expect, it } from 'vitest'
import { toRegion, toViewport } from './region'

describe('the zoomed part of a map', () => {
  it('keeps its middle and width on a screen of another size', () => {
    const region = toRegion({ x: -100, y: -50, zoom: 2 }, { width: 800, height: 600 })
    expect(region).toEqual({ cx: 250, cy: 175, width: 400 })
    expect(toViewport(region, { width: 1600, height: 1200 })).toEqual({ x: -200, y: -100, zoom: 4 })
  })
})
