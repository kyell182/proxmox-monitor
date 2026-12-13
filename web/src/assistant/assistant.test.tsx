import { cleanup, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { AiPanel } from '../ai-panel/AiPanel'

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

describe('Assistant', () => {
  it('shows nothing without an AI model', async () => {
    const fetch = vi.fn(async () => new Response('{}', { status: 404 }))
    vi.stubGlobal('fetch', fetch)
    render(<AiPanel />)
    await vi.waitFor(() => expect(fetch).toHaveBeenCalled())
    expect(screen.queryByRole('button')).toBeNull()
  })

  it('says so when the answer ends without a word', async () => {
    vi.stubGlobal('fetch', async (_: string, init?: RequestInit) =>
      new Response(init?.method === 'POST' ? '' : '{"model":"qwen","models":["qwen"]}'))
    render(<AiPanel />)
    const user = userEvent.setup()
    await user.click(await screen.findByRole('button', { name: 'Assistent' }))
    await user.type(screen.getByLabelText('Vraag'), 'Hallo{Enter}')
    expect(await screen.findByText(/Geen antwoord gekregen/)).toBeTruthy()
  })

  it('shows what the monitor says under an answer', async () => {
    const lines = '{"type":"text","text":"Hij is verwijderd."}\n{"type":"check","text":"Niets uitgevoerd."}\n'
    vi.stubGlobal('fetch', async (_: string, init?: RequestInit) =>
      new Response(init?.method === 'POST' ? lines : '{"model":"qwen","models":["qwen"]}'))
    render(<AiPanel />)
    const user = userEvent.setup()
    await user.click(await screen.findByRole('button', { name: 'Assistent' }))
    await user.type(screen.getByLabelText('Vraag'), 'weg-01{Enter}')
    expect((await screen.findByText('Niets uitgevoerd.')).className).toBe('assistant__check')
  })

  it('asks about the location on the page, or the one picked in the window', async () => {
    const asked: string[] = []
    const info = '{"model":"qwen","models":["qwen"],"locations":[{"id":"home","name":"Thuis","canPropose":true},{"id":"school","name":"School","canPropose":false}]}'
    vi.stubGlobal('fetch', async (_: string, init?: RequestInit) => {
      if (init?.method !== 'POST') return new Response(info)
      asked.push(JSON.parse(String(init.body)).location)
      return new Response('{"type":"text","text":"Goed."}\n')
    })
    render(<AiPanel viewedSiteId="school" />)
    const user = userEvent.setup()
    await user.click(await screen.findByRole('button', { name: 'Assistent' }))
    expect(screen.getByText('Hier alleen vragen, niets voorstellen.')).toBeTruthy()
    await user.type(screen.getByLabelText('Vraag'), 'Eerste{Enter}')
    await user.selectOptions(screen.getByLabelText('Locatie'), 'home')
    await user.type(screen.getByLabelText('Vraag'), 'Tweede{Enter}')
    await vi.waitFor(() => expect(asked).toEqual(['school', 'home']))
  })

  it('shows the answer that streams in', async () => {
    const lines = '{"type":"tool","name":"problemen"}\n{"type":"text","text":"Alles "}\n{"type":"text","text":"goed."}\n'
    vi.stubGlobal('fetch', async (_: string, init?: RequestInit) =>
      new Response(init?.method === 'POST' ? lines : '{"model":"qwen","models":["qwen","big"]}'))
    render(<AiPanel />)
    const user = userEvent.setup()
    await user.click(await screen.findByRole('button', { name: 'Assistent' }))
    await user.selectOptions(screen.getByLabelText('Model'), 'big')
    await user.type(screen.getByLabelText('Vraag'), 'Is er iets mis?{Enter}')
    expect(await screen.findByText('Alles goed.')).toBeTruthy()
  })
})
