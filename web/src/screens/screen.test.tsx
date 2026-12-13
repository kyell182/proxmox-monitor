import { cleanup, render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { SAMPLE_SITES } from '../sites/sampleSites'
import { buildPages } from './pages/buildPages'
import { screenLink, screenTokenFrom, type Screen } from './screen'
import { INVALID_LINK } from './screenApi'
import { ScreenView } from './ScreenView'

const gang: Screen = { id: 'a', name: 'Gang', panels: ['attention', 'storage'], siteIds: [], rotateSeconds: 0, zoomPercent: 125, theme: 'dark', palette: 'default' }

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

describe('screen link', () => {
  it('keeps the key after the #', () => {
    expect(screenTokenFrom(new URL(screenLink('https://monitor.example', 'abc')).hash)).toBe('abc')
    expect(screenTokenFrom('')).toBeNull()
  })
})

describe('buildPages', () => {
  it('shows an overview once and other panels once per location', () => {
    const titles = buildPages({ screen: gang, sites: SAMPLE_SITES.slice(0, 2) }).map((page) => page.title)
    expect(titles).toEqual(['Aandachtspunten', 'Homelab · Opslag', 'School: mechatronica · Opslag'])
  })

  it('spreads the charts and a long list over pages when the screen turns', () => {
    const turning: Screen = { ...gang, panels: ['guests', 'history'], rotateSeconds: 10 }
    const titles = buildPages({ screen: turning, sites: [SAMPLE_SITES[0]] }, 420).map((page) => page.title)
    expect(titles).toContain('Homelab · Grafieken: Geheugen')
    expect(titles[0]).toMatch(/^Homelab · VM's en containers \(1 van \d+\)$/)
  })
})

describe('ScreenView', () => {
  it('sends its key and shows the chosen panels', async () => {
    const fetch = vi.fn().mockResolvedValue(new Response(JSON.stringify({ screen: gang, sites: [SAMPLE_SITES[0]] })))
    vi.stubGlobal('fetch', fetch)
    render(<ScreenView token="abc" />)
    expect(await screen.findByText('Homelab · Opslag')).toBeTruthy()
    expect(fetch).toHaveBeenCalledWith('/api/screen', { headers: { Authorization: 'Bearer abc' } })
  })

  it('says so when the link is no longer valid', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response('{}', { status: 401 })))
    render(<ScreenView token="old" />)
    expect(await screen.findByText(INVALID_LINK)).toBeTruthy()
  })
})
