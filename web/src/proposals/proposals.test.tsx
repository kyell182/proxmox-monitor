import { cleanup, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { Proposals } from './Proposals'
import type { Proposal } from './proposalsApi'

const PROPOSAL: Proposal = {
  id: 'p1', names: ['web-01'], changes: [['Geheugen per machine', '2048 MB']], warnings: [], needsPassword: true,
  askedBy: 'MCP', createdAt: 0, state: 'waiting', approvedBy: null, results: [],
}

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

describe('Proposals', () => {
  it('shows what will change and approves only on the click, with a password', async () => {
    const posts: [string, unknown][] = []
    vi.stubGlobal('fetch', async (url: string, init?: RequestInit) => {
      if (init?.method === 'POST') posts.push([url, init.body])
      return new Response(JSON.stringify([PROPOSAL]))
    })
    render(<Proposals />)
    const user = userEvent.setup()
    await user.click(await screen.findByRole('button', { name: 'Voorstellen (1)' }))
    expect(screen.getByText('2048 MB')).toBeTruthy()
    const approve = screen.getByRole('button', { name: 'Goedkeuren en aanmaken' })
    await user.click(approve)
    expect(posts).toEqual([])
    await user.type(screen.getByLabelText(/Wachtwoord/), 'heel-geheim')
    await user.click(approve)
    expect(posts).toEqual([['/api/proposals/p1/approve', '{"password":"heel-geheim"}']])
  })
})
