import { renderHook } from '@testing-library/react'
import { expect, it } from 'vitest'
import type { Proposal } from '../proposals/proposalsApi'
import { useRecentProposals } from './useRecentProposals'

const proposal = (id: string, state: Proposal['state'], createdAt: number) => ({ id, state, createdAt }) as Proposal

it('keeps a card where it came in and drops what was turned down', () => {
  const { result, rerender } = renderHook(({ proposals, count }) => useRecentProposals(proposals, count), {
    initialProps: { proposals: [proposal('a', 'waiting', 1)], count: 1 },
  })
  const places = () => result.current.map((one) => [one.proposal.id, one.after])
  expect(places()).toEqual([['a', 2]])

  rerender({ proposals: [proposal('a', 'done', 1), proposal('b', 'waiting', 2)], count: 4 })
  expect(places()).toEqual([['a', 2], ['b', 4]])

  rerender({ proposals: [proposal('a', 'done', 1), proposal('b', 'rejected', 2)], count: 6 })
  expect(places()).toEqual([['a', 2]])

  rerender({ proposals: [proposal('a', 'done', 1)], count: 0 })
  expect(places()).toEqual([])
})
