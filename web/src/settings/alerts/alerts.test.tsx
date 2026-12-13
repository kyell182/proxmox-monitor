import { cleanup, render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { splitList, type Rule } from './alerts'
import { RulesSection } from './RulesSection'

const starter: Rule = { id: 'r1', name: 'Ernstige problemen', reasons: ['node_offline'], siteIds: [], tags: [], recipients: [], delayMinutes: 5, sendResolved: true, useWebhook: false, usePush: false, isEnabled: true }

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

describe('alert rules', () => {
  it('splits the receivers however they are typed', () => {
    expect(splitList(' a@x.be, b@x.be; c@x.be ')).toEqual(['a@x.be', 'b@x.be', 'c@x.be'])
  })

  it('fills in a new rule from a template', async () => {
    const fetch = vi.fn(async () => new Response('[]'))
    vi.stubGlobal('fetch', fetch)
    render(<RulesSection />)
    await userEvent.click(screen.getByRole('button', { name: 'Regel toevoegen' }))
    await userEvent.click(screen.getByRole('button', { name: 'Back-ups' }))
    await userEvent.type(screen.getByLabelText(/Naar wie/), 'a@x.be')
    await userEvent.click(screen.getByRole('button', { name: 'Opslaan' }))

    const body = JSON.stringify({ name: 'Back-ups', reasons: ['backup_job_off', 'guest_not_backed_up'], siteIds: [], tags: [], recipients: ['a@x.be'], delayMinutes: 1440, sendResolved: false, useWebhook: false, usePush: false, isEnabled: true })
    await waitFor(() => expect(fetch).toHaveBeenCalledWith('/api/settings/alerts/rules', expect.objectContaining({ method: 'POST', body })))
  })

  it('saves who gets a rule', async () => {
    const fetch = vi.fn(async (url: string) => new Response(JSON.stringify(url.includes('/rules') ? [starter] : [])))
    vi.stubGlobal('fetch', fetch)
    render(<RulesSection />)
    expect(await screen.findByText('Nog geen ontvanger')).toBeTruthy()

    await userEvent.click(screen.getByRole('button', { name: 'Wijzigen' }))
    await userEvent.type(screen.getByLabelText(/Naar wie/), 'a@x.be, b@x.be')
    await userEvent.click(screen.getByRole('button', { name: 'Opslaan' }))

    const body = JSON.stringify({ ...starter, recipients: ['a@x.be', 'b@x.be'] })
    await waitFor(() => expect(fetch).toHaveBeenCalledWith('/api/settings/alerts/rules/r1', expect.objectContaining({ method: 'PUT', body })))
  })
})
