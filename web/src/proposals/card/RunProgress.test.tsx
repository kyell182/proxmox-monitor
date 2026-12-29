import { act, cleanup, render, screen } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import type { Proposal } from '../proposalsApi'
import { RunProgress } from './RunProgress'

afterEach(cleanup)

it('shows the machine being made, its step and what still waits', () => {
  const proposal = { names: ['les-01', 'les-02', 'les-03'], results: [{ name: 'les-01', ok: true }], busy: { 'les-02': 'Starten' } } as unknown as Proposal
  render(<RunProgress proposal={proposal} />)

  expect(screen.getByRole('status').textContent).toContain('2 van 3: les-02 — Starten…')
  expect(screen.getByText('Wacht nog: les-03')).toBeTruthy()
})

it('ticks off the steps of the current machine', () => {
  const proposal = { names: ['les-01'], results: [], busy: { 'les-01': 'Starten' }, steps: ['VM aanmaken', 'Starten', 'Wachten op het netwerk'] } as unknown as Proposal
  render(<RunProgress proposal={proposal} />)

  const [made, busy, next] = screen.getAllByRole('listitem')
  expect(made.textContent).toBe('✓VM aanmaken')
  expect(busy.getAttribute('aria-current')).toBe('step')
  expect(next.textContent).toBe('3Wachten op het netwerk')
})

it('lists every machine that is being made side by side', () => {
  const proposal = { names: ['les-01', 'les-02', 'les-03'], results: [], busy: { 'les-01': 'Starten', 'les-02': 'VM aanmaken' }, steps: ['VM aanmaken', 'Starten'] } as unknown as Proposal
  render(<RunProgress proposal={proposal} />)

  const text = screen.getByRole('status').textContent
  expect(text).toContain('0 van 3 klaar, 2 tegelijk bezig')
  expect(text).toContain('les-02 — VM aanmaken')
  expect(text).toContain('Wacht nog: les-03')
})

it('counts how long it is busy', () => {
  vi.useFakeTimers()
  vi.setSystemTime(1_000_000_000)
  const proposal = { names: ['les-01'], results: [], startedAt: 1_000_000 - 65 } as unknown as Proposal
  render(<RunProgress proposal={proposal} />)
  expect(screen.getByText('Al 1:05 bezig')).toBeTruthy()

  act(() => void vi.advanceTimersByTime(3_600_000))

  expect(screen.getByText('Al 1:01:05 bezig')).toBeTruthy()
  vi.useRealTimers()
})
