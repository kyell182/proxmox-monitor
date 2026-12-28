import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { LimitsSection } from './LimitsSection'

const DEFAULTS = { machines: 20, memoryGb: 8, cores: 4, diskGb: 64, parallel: 1 }
const VIEW = { ...DEFAULTS, fromEnvironment: false, highest: { machines: 200, memoryGb: 1024, cores: 128, diskGb: 4096, parallel: 20 } }

describe('LimitsSection', () => {
  afterEach(() => vi.unstubAllGlobals())

  it('saves the borders an administrator types', async () => {
    const sent: unknown[] = []
    vi.stubGlobal('fetch', (_url: string, init?: RequestInit) => {
      if (init?.method === 'PUT') sent.push(JSON.parse(String(init.body)))
      return Promise.resolve(new Response(JSON.stringify(VIEW), { headers: { 'Content-Type': 'application/json' } }))
    })
    render(<LimitsSection />)
    const user = userEvent.setup()
    const machines = await screen.findByLabelText('Machines per voorstel')

    await user.clear(machines)
    await user.type(machines, '60')
    await user.click(screen.getByRole('button', { name: 'Grenzen opslaan' }))

    expect(sent).toEqual([{ ...DEFAULTS, machines: 60 }])
  })
})
