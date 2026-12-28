import { cleanup, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { AiPanel } from '../ai-panel/AiPanel'
import type { Proposal } from './proposalsApi'

const PROPOSAL: Proposal = {
  id: 'p1', names: ['web-01'], changes: [['Geheugen per machine', '2048 MB']], warnings: [], needsPassword: true, allowsUsername: true, confirmName: null, script: '',
  askedBy: 'MCP', createdAt: 0, state: 'waiting', approvedBy: null, results: [],
}

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

describe('Proposals', () => {
  it('shows what will change and approves only on the click, with an account', async () => {
    const posts: [string, unknown][] = []
    vi.stubGlobal('fetch', async (url: string, init?: RequestInit) => {
      if (init?.method === 'POST') posts.push([url, init.body])
      return new Response(JSON.stringify([PROPOSAL]))
    })
    render(<AiPanel />)
    const user = userEvent.setup()
    await user.click(await screen.findByRole('button', { name: 'Voorstellen (1)' }))
    expect(screen.getByText('2048 MB')).toBeTruthy()
    const approve = screen.getByRole('button', { name: 'Goedkeuren en uitvoeren' })
    await user.click(approve)
    expect(posts).toEqual([])
    await user.type(screen.getByLabelText(/Gebruikersnaam/), 'jan')
    await user.type(screen.getByLabelText(/wachtwoord voor jan/), 'heel-geheim')
    await user.click(approve)
    expect(posts).toEqual([['/api/proposals/p1/approve', '{"username":"jan","password":"heel-geheim","rootPassword":"","confirmName":""}']])
  })

  it('shows the whole script and its output as plain text', async () => {
    const script = 'apt-get update\n<img src=x onerror=alert(1)>\n'
    const results = [{ name: 'web-01', vmid: 100, ok: true, message: '', output: 'klaar' }]
    vi.stubGlobal('fetch', async () => new Response(JSON.stringify([{ ...PROPOSAL, script, results }])))
    const { container } = render(<AiPanel />)
    await userEvent.setup().click(await screen.findByRole('button', { name: 'Voorstellen (1)' }))
    expect([...container.querySelectorAll('pre')].map((block) => block.textContent)).toEqual([script, 'klaar'])
    expect(container.querySelector('img')).toBeNull()
  })

  it('says which machines of a series were never made', async () => {
    const results = [{ name: 'web-01', vmid: 100, ok: false, message: 'mislukt', output: '' }]
    const failed = { ...PROPOSAL, names: ['web-01', 'web-02', 'web-03'], state: 'failed', results }
    vi.stubGlobal('fetch', async () => new Response(JSON.stringify([PROPOSAL, failed])))
    render(<AiPanel />)
    await userEvent.setup().click(await screen.findByRole('button', { name: 'Voorstellen (1)' }))
    expect(screen.getByText('De reeks stopte bij deze fout. Niet uitgevoerd: web-02, web-03.')).toBeTruthy()
  })

  it('folds what is over into one line and leaves what waits open', async () => {
    const done = { ...PROPOSAL, id: 'p0', state: 'done', changes: [['Actie', 'schijf vergroten']] }
    vi.stubGlobal('fetch', async () => new Response(JSON.stringify([PROPOSAL, done])))
    const { container } = render(<AiPanel />)
    await userEvent.setup().click(await screen.findByRole('button', { name: 'Voorstellen (1)' }))
    expect([...container.querySelectorAll<HTMLDetailsElement>('.proposal')].map((card) => card.open)).toEqual([true, false])
    expect(screen.getByText('Schijf vergroten · web-01')).toBeTruthy()
  })

  it('keeps the button off until the name of a risky machine is typed', async () => {
    vi.stubGlobal('fetch', async () => new Response(JSON.stringify([{ ...PROPOSAL, needsPassword: false, allowsUsername: false, confirmName: 'proxy' }])))
    render(<AiPanel />)
    const user = userEvent.setup()
    await user.click(await screen.findByRole('button', { name: 'Voorstellen (1)' }))
    const approve = screen.getByRole<HTMLButtonElement>('button', { name: 'Goedkeuren en uitvoeren' })
    expect(approve.disabled).toBe(true)
    await user.type(screen.getByLabelText(/om te bevestigen/), 'proxy')
    expect(approve.disabled).toBe(false)
  })
})

it('shows what the second AI thought, and no button for what it rejected', async () => {
  const review = { verdict: 'afgekeurd', model: 'slim', judgements: [{ criterion: 'Script: toegang', verdict: 'afgekeurd', reason: 'Zet de firewall uit.' }] }
  vi.stubGlobal('fetch', async () => new Response(JSON.stringify([PROPOSAL, { ...PROPOSAL, id: 'p2', state: 'blocked', review }])))
  render(<AiPanel />)
  await userEvent.setup().click(await screen.findByRole('button', { name: 'Voorstellen (1)' }))
  expect(screen.getByText('Afgekeurd door controle')).toBeTruthy()
  expect(screen.getByText('Zet de firewall uit.')).toBeTruthy()
  expect(screen.getAllByRole('button', { name: 'Goedkeuren en uitvoeren' })).toHaveLength(1)
})

it('asks a username for a new VM and no password for root', async () => {
  vi.stubGlobal('fetch', async () => new Response(JSON.stringify([{ ...PROPOSAL, requiresUsername: true }])))
  render(<AiPanel />)
  const user = userEvent.setup()
  await user.click(await screen.findByRole('button', { name: 'Voorstellen (1)' }))
  const name = screen.getByLabelText(/Gebruikersnaam/) as HTMLInputElement
  expect(name.required).toBe(true)
  await user.type(name, 'les')
  expect(screen.getByLabelText(/wachtwoord voor les/)).toBeTruthy()
  expect(screen.queryByLabelText(/Wachtwoord voor root/)).toBeNull()
})

it('asks for an account per machine and shows the passwords once', async () => {
  const bodies: string[] = []
  const two = { ...PROPOSAL, names: ['les-01', 'les-02'] }
  const accounts = [{ machine: 'les-01', username: 'jan', password: 'abc234def567' }]
  vi.stubGlobal('fetch', async (_: string, init?: RequestInit) => {
    if (init?.method !== 'POST') return new Response(JSON.stringify([two]))
    bodies.push(String(init.body))
    return new Response(JSON.stringify({ ...two, accounts }))
  })
  render(<AiPanel />)
  const user = userEvent.setup()
  await user.click(await screen.findByRole('button', { name: 'Voorstellen (1)' }))
  await user.click(screen.getByLabelText('Een account per machine'))
  await user.type(screen.getByLabelText(/Namen, één per regel/), 'Jan\nAn')
  await user.click(screen.getByRole('button', { name: 'Goedkeuren en uitvoeren' }))
  expect(JSON.parse(bodies[0])).toMatchObject({ perMachine: true, usernames: ['Jan', 'An'], password: '' })
  expect(await screen.findByText('abc234def567')).toBeTruthy()
})
