import { cleanup, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { ScreensSection } from './ScreensSection'

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

const answer = (body: unknown) => Promise.resolve(new Response(JSON.stringify(body)))

describe('ScreensSection', () => {
  it('shows the link of a new screen right away', async () => {
    vi.stubGlobal('fetch', vi.fn((url: string, init?: RequestInit) => {
      if (url.endsWith('/link')) return answer({ token: 'abc' })
      if (init?.method === 'POST') return answer({ id: 's1', name: 'Gang' })
      return answer([])
    }))
    render(<ScreensSection />)
    await userEvent.click(screen.getByRole('button', { name: 'Scherm toevoegen' }))
    await userEvent.type(screen.getByPlaceholderText('Tv in de gang'), 'Gang')
    await userEvent.click(screen.getByRole('button', { name: 'Opslaan' }))
    expect(await screen.findByText(/#scherm=abc/)).toBeTruthy()
  })
})
