import { describe, expect, it } from 'vitest'
import { pinchView } from './pinch'

describe('pinching a chart', () => {
  it('zooms in on what is between spreading fingers', () => {
    const view = pinchView([0.4, 0.6], [0.3, 0.7])!
    expect(view.from).toBeCloseTo(0.25)
    expect(view.to).toBeCloseTo(0.75)
  })

  it('asks for more than the view when the fingers come together', () => {
    const view = pinchView([0.2, 0.8], [0.35, 0.65])!
    expect(view.to - view.from).toBeCloseTo(2)
  })

  it('keeps the order of the fingers', () => {
    expect(pinchView([0.6, 0.4], [0.7, 0.3])!.to).toBeCloseTo(0.75)
  })

  it('ignores fingers that are too close or cross each other', () => {
    expect(pinchView([0.5, 0.52], [0.3, 0.7])).toBeNull()
    expect(pinchView([0.3, 0.7], [0.7, 0.3])).toBeNull()
  })
})
