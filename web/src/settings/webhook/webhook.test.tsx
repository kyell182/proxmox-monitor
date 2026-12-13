import { cleanup, render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { WebhookSection } from './WebhookSection'

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

describe('webhook settings', () => {
  it('saves the address with its secret', async () => {
    const fetch = vi.fn(async () => new Response('null'))
    vi.stubGlobal('fetch', fetch)
    render(<WebhookSection />)
    await userEvent.type(await screen.findByLabelText('Webhook-adres'), 'https://n8n.example/webhook/x')
    await userEvent.type(screen.getByLabelText(/Geheim/), 'een-lang-geheim-123')
    await userEvent.click(screen.getByRole('button', { name: 'Webhook opslaan' }))

    const body = JSON.stringify({ url: 'https://n8n.example/webhook/x', secret: 'een-lang-geheim-123', tellsProposals: true })
    await waitFor(() => expect(fetch).toHaveBeenCalledWith('/api/settings/webhook', expect.objectContaining({ method: 'PUT', body })))
  })
})
