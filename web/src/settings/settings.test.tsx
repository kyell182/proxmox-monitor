import { cleanup, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { agentEnv } from './agents/agentEnv'
import { fieldsFor, toInput } from './connections/formFields'
import { SettingsPage } from './SettingsPage'

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

function answer(body: unknown, status = 200) {
  return Promise.resolve(new Response(JSON.stringify(body), { status }))
}

describe('toInput', () => {
  it('reads one address per line or comma', () => {
    const fields = { ...fieldsFor(null), addresses: 'https://a:8006\n https://b:8006, ' }
    expect(toInput(fields).urls).toEqual(['https://a:8006', 'https://b:8006'])
  })
})

describe('agentEnv', () => {
  it('fills in the monitor, the token and the location', () => {
    const text = agentEnv({ siteId: 'school', token: 'abc' }, 'https://monitor.example')
    expect(text).toContain('MONITOR_URL=https://monitor.example\nAGENT_TOKEN=abc\nPROXMOX_SITE_ID=school')
  })
})

describe('SettingsPage', () => {
  it('shows the reason when the server refuses a connection', async () => {
    vi.stubGlobal('fetch', (url: string, init?: RequestInit) => {
      if (init?.method === 'POST') return answer({ detail: 'Vul het geheim van het token in' }, 422)
      // Lists are empty; the single settings of the AI actions are absent.
      return answer(['vlans', 'limits', 'review'].some((part) => url.includes(part)) ? null : [])
    })
    render(<SettingsPage onBack={() => {}} />)
    const user = userEvent.setup()
    await user.click(screen.getByRole('tab', { name: 'Verbindingen' }))
    await user.click(await screen.findByRole('button', { name: 'Verbinding toevoegen' }))
    await user.type(screen.getByLabelText('Naam'), 'School')
    await user.type(screen.getByLabelText('Token-id'), 'm@pve!t')
    await user.type(screen.getByLabelText('Token-geheim'), 's')
    await user.type(screen.getByLabelText(/^Adres/), 'https://a:8006')
    await user.click(screen.getByRole('button', { name: 'Opslaan' }))
    expect(await screen.findByText('Vul het geheim van het token in')).toBeTruthy()
  })
})
