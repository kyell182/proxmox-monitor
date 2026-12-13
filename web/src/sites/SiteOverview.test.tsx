import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import { App } from '../App'
import { SAMPLE_SITES } from './sampleSites'
import type { SiteStreamOpener } from './siteStream'

const loadUser = async () => ({ username: 'kyell', name: 'Kyell', role: 'admin' as const })

const noHistory = async () => []

const streamSampleSites: SiteStreamOpener = ({ onSites }) => {
  onSites(SAMPLE_SITES)
  return () => {}
}

describe('the overview', () => {
  it('shows every site and what needs attention', async () => {
    render(<App loadHistory={noHistory} loadUser={loadUser} openStream={streamSampleSites} />)
    expect(await screen.findByRole('button', { name: 'Open Homelab' })).toBeTruthy()
    expect(screen.getByRole('heading', { name: 'Aandacht nodig' })).toBeTruthy()
    expect(screen.getByText('Geen meting meer ontvangen')).toBeTruthy()
  })

  it('opens a site with its guests and goes back', async () => {
    render(<App loadHistory={noHistory} loadUser={loadUser} openStream={streamSampleSites} />)
    await userEvent.click(await screen.findByRole('button', { name: 'Open Homelab' }))
    expect(screen.getByRole('heading', { name: 'Homelab' })).toBeTruthy()
    expect(screen.getByText('jellyfin')).toBeTruthy()
    await userEvent.click(screen.getByRole('button', { name: /Alle locaties/ }))
    expect(screen.getByRole('heading', { name: 'Overzicht' })).toBeTruthy()
  })

  it('filters the guests of a site on running or stopped', async () => {
    render(<App loadHistory={noHistory} loadUser={loadUser} openStream={streamSampleSites} />)
    await userEvent.click(await screen.findByRole('button', { name: 'Open Homelab' }))
    await userEvent.click(screen.getByRole('button', { name: 'Uit' }))
    expect(screen.queryByText('jellyfin')).toBeNull()
    expect(screen.getByText('proxy')).toBeTruthy()
  })

  it('says so when the server cannot be reached', async () => {
    const failingStream: SiteStreamOpener = ({ onError }) => {
      onError('boem')
      return () => {}
    }
    render(<App loadHistory={noHistory} loadUser={loadUser} openStream={failingStream} />)
    expect(await screen.findByRole('alert')).toBeTruthy()
    expect(screen.getByText(/Geen verbinding met de server/)).toBeTruthy()
  })

  it('shows who is logged in', async () => {
    render(<App loadHistory={noHistory} loadUser={loadUser} openStream={streamSampleSites} />)
    expect(await screen.findByText(/beheerder/)).toBeTruthy()
    expect(screen.queryByRole('button', { name: 'Uitloggen' })).toBeNull()
    await userEvent.click(screen.getByRole('button', { name: 'Menu' }))
    expect(screen.getByRole('button', { name: 'Uitloggen' })).toBeTruthy()
    expect(screen.getByRole('button', { name: 'Instellingen' })).toBeTruthy()
  })

  it('sends a visitor without login to the login page', async () => {
    const goToLogin = vi.fn()
    render(<App loadUser={async () => null} openStream={streamSampleSites} onLoginRequired={goToLogin} />)
    await screen.findByText(/Doorsturen naar inloggen/)
    expect(goToLogin).toHaveBeenCalledOnce()
  })
})
