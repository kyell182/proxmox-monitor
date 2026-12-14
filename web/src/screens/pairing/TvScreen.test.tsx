import { cleanup, render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { TvScreen } from './TvScreen'

afterEach(() => {
  cleanup()
  localStorage.clear()
  vi.unstubAllGlobals()
})

const answer = (body: unknown, status = 200) => Promise.resolve(new Response(JSON.stringify(body), { status }))

describe('TvScreen', () => {
  it('shows a code when this tv has no screen yet', async () => {
    vi.stubGlobal('fetch', vi.fn(() => answer({ code: '042137', secret: 's' }, 201)))
    render(<TvScreen />)
    expect(await screen.findByText('042137')).toBeTruthy()
  })

  it('forgets a link that stopped working and shows a code again', async () => {
    localStorage.setItem('proxmox-monitor:tv-screen', 'old')
    vi.stubGlobal('fetch', vi.fn((url: string) => (url === '/api/pair' ? answer({ code: '555000', secret: 's' }, 201) : answer({}, 401))))
    render(<TvScreen />)
    expect(await screen.findByText('555000')).toBeTruthy()
    expect(localStorage.getItem('proxmox-monitor:tv-screen')).toBeNull()
  })
})
