import { afterEach, describe, expect, it, vi } from 'vitest'
import { openSiteStream } from './siteStream'

class FakeEventSource {
  static CLOSED = 2
  static opened: FakeEventSource[] = []
  readyState = 0
  onmessage: unknown
  onerror: () => void = () => {}
  close = () => {
    this.readyState = FakeEventSource.CLOSED
  }

  constructor() {
    FakeEventSource.opened.push(this)
  }

  fail(readyState: number) {
    this.readyState = readyState
    this.onerror()
  }
}

function listen() {
  vi.useFakeTimers()
  vi.stubGlobal('EventSource', FakeEventSource)
  FakeEventSource.opened = []
  return openSiteStream({ onSites: () => {}, onError: () => {} })
}

afterEach(() => {
  vi.useRealTimers()
  vi.unstubAllGlobals()
})

describe('openSiteStream', () => {
  it('opens a new stream when the browser gave up', () => {
    listen()
    FakeEventSource.opened[0].fail(FakeEventSource.CLOSED)
    vi.advanceTimersByTime(5000)
    expect(FakeEventSource.opened).toHaveLength(2)
  })

  it('leaves it to the browser while that is still reconnecting', () => {
    listen()
    FakeEventSource.opened[0].fail(0)
    vi.advanceTimersByTime(60000)
    expect(FakeEventSource.opened).toHaveLength(1)
  })

  it('opens nothing more after being stopped', () => {
    const stop = listen()
    FakeEventSource.opened[0].fail(FakeEventSource.CLOSED)
    stop()
    vi.advanceTimersByTime(60000)
    expect(FakeEventSource.opened).toHaveLength(1)
  })
})
