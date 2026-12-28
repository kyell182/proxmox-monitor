import { cleanup, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, expect, it, vi } from 'vitest'
import { ReviewSection } from './ReviewSection'

const VIEW = { enabled: false, url: '', model: '', hasKey: false, ownRules: '', maxAttempts: 3, modelFromEnvironment: false, attemptsFromEnvironment: false }

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

it('turns the check on with a model, rules and a number of attempts', async () => {
  const saved: unknown[] = []
  vi.stubGlobal('fetch', async (_: string, init?: RequestInit) => {
    if (init?.method === 'PUT') saved.push(JSON.parse(String(init.body)))
    return new Response(JSON.stringify(VIEW))
  })
  render(<ReviewSection />)
  const user = userEvent.setup()
  await user.click(await screen.findByLabelText('Elk voorstel laten controleren'))
  await user.type(screen.getByLabelText(/^Model/), 'slim')
  await user.type(screen.getByLabelText(/Eigen regels/), 'Geen telnet.')
  await user.click(screen.getByRole('button', { name: 'Controle opslaan' }))
  expect(saved).toEqual([{ enabled: true, url: '', model: 'slim', key: '', ownRules: 'Geen telnet.', maxAttempts: 3 }])
})
