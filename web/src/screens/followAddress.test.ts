import { afterEach, describe, expect, it, vi } from 'vitest'
import { followAddress } from './followAddress'

const goTo = (hash: string) => {
  window.history.replaceState(null, '', hash || '/')
  window.dispatchEvent(new HashChangeEvent('hashchange'))
}

describe('followAddress', () => {
  afterEach(() => window.history.replaceState(null, '', '/'))

  it('loads again when another screen is asked for', () => {
    const reload = vi.fn()
    const stop = followAddress('first', reload)

    goTo('#scherm=first')
    expect(reload).not.toHaveBeenCalled()

    goTo('#scherm=second')
    expect(reload).toHaveBeenCalledOnce()
    stop()
  })
})
