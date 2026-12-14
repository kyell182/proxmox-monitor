import { renderHook } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { CHECK_EVERY_MS, useReloadOnNewVersion } from './useReloadOnNewVersion'

const page = (script: string) => `<script type="module" src="/assets/${script}"></script>`

function serve(html: string, ok = true) {
  vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok, text: () => Promise.resolve(html) }))
}

async function reloadsAfterCheck() {
  const reload = vi.fn()
  renderHook(() => useReloadOnNewVersion(reload))
  await vi.advanceTimersByTimeAsync(CHECK_EVERY_MS)
  return reload.mock.calls.length
}

beforeEach(() => {
  vi.useFakeTimers()
  const running = document.createElement('script')
  running.setAttribute('src', '/assets/index-old.js')
  document.head.append(running)
})

afterEach(() => {
  document.head.innerHTML = ''
  vi.unstubAllGlobals()
  vi.useRealTimers()
})

describe('useReloadOnNewVersion', () => {
  it('reloads when the server has another program', async () => {
    serve(page('index-new.js'))
    expect(await reloadsAfterCheck()).toBe(1)
  })

  it('stays while the program is the same', async () => {
    serve(page('index-old.js'))
    expect(await reloadsAfterCheck()).toBe(0)
  })

  it('stays when a proxy answers with an error page', async () => {
    serve(page('index-new.js'), false)
    expect(await reloadsAfterCheck()).toBe(0)
  })

  it('stays while the server does not answer', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new Error('offline')))
    expect(await reloadsAfterCheck()).toBe(0)
  })
})
