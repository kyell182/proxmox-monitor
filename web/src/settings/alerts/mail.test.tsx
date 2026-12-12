import { cleanup, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { MailSection } from './MailSection'

const stored = { host: 'mail.example', port: 587, security: 'starttls', username: 'bot', sender: 'bot@example.org', hasPassword: true, lastError: null }

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

describe('mail settings', () => {
  it('sends a test mail only once what was typed is saved', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => new Response(JSON.stringify(stored))))
    render(<MailSection />)
    const button = await screen.findByRole<HTMLButtonElement>('button', { name: 'Testmail' })
    expect(button.disabled).toBe(false)

    await userEvent.type(screen.getByLabelText('Gebruikersnaam'), '2')
    expect(button.disabled).toBe(true)

    await userEvent.click(screen.getByRole('button', { name: 'Mailserver opslaan' }))
    expect(button.disabled).toBe(false)
  })
})
