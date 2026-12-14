import { describe, expect, it } from 'vitest'
import { applyTransparent, wantsTransparent } from './transparent'

describe('transparent screen', () => {
  it('is asked for with ?doorzichtig or ?transparent', () => {
    expect(wantsTransparent('?doorzichtig')).toBe(true)
    expect(wantsTransparent('?transparent=1')).toBe(true)
    expect(wantsTransparent('?zoom=2&doorzichtig')).toBe(true)
  })

  it('keeps its background otherwise', () => {
    expect(wantsTransparent('')).toBe(false)
    expect(wantsTransparent('?doorzichtig=0')).toBe(false)
    expect(wantsTransparent('?andere=1')).toBe(false)
  })

  it('marks the page so the stylesheet can drop the background', () => {
    applyTransparent('?doorzichtig')
    expect(document.documentElement.hasAttribute('data-transparent')).toBe(true)
    applyTransparent('')
    expect(document.documentElement.hasAttribute('data-transparent')).toBe(false)
  })
})
