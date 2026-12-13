import { cleanup, render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { PushSection } from './PushSection'

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

const off = { isEnabled: false, publicKey: '', deviceCount: 0, lastError: null }

describe('push settings', () => {
  it('shows nothing but the switch while off, and switches on', async () => {
    const fetch = vi.fn(async () => new Response(JSON.stringify(off)))
    vi.stubGlobal('fetch', fetch)
    render(<PushSection />)
    await userEvent.click(await screen.findByLabelText('Pushmeldingen aan'))

    expect(screen.queryByRole('button', { name: 'Meldingen op dit toestel' })).toBeNull()
    await waitFor(() => expect(fetch).toHaveBeenCalledWith('/api/settings/push', expect.objectContaining({ method: 'PUT', body: '{"isEnabled":true}' })))
  })
})
