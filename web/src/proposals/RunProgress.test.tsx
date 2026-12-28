import { cleanup, render, screen } from '@testing-library/react'
import { afterEach, expect, it } from 'vitest'
import type { Proposal } from './proposalsApi'
import { RunProgress } from './RunProgress'

afterEach(cleanup)

it('shows the machine being made, its step and what still waits', () => {
  const proposal = { names: ['les-01', 'les-02', 'les-03'], results: [{ name: 'les-01', ok: true }], step: 'Starten' } as unknown as Proposal
  render(<RunProgress proposal={proposal} />)

  expect(screen.getByRole('status').textContent).toContain('2 van 3: les-02 — Starten…')
  expect(screen.getByText('Wacht nog: les-03')).toBeTruthy()
})
