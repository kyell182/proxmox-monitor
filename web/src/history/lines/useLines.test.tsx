import { act, renderHook } from '@testing-library/react'
import type { ReactNode } from 'react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { HistoryProvider } from '../HistoryContext'
import { useLines } from './useLines'

const point = { time: 1, cpu: 0.5 }

afterEach(() => vi.useRealTimers())

describe('useLines', () => {
  it('asks again shortly while a line is still on its way', async () => {
    vi.useFakeTimers()
    const load = vi.fn().mockResolvedValueOnce({}).mockResolvedValue({ 'qemu/100': [point] })
    const wrapper = ({ children }: { children: ReactNode }) => <HistoryProvider loader={async () => []} linesLoader={load}>{children}</HistoryProvider>
    const { result } = renderHook(() => useLines('school', 'day', ['qemu/100']), { wrapper })

    await act(() => vi.advanceTimersByTimeAsync(0))
    expect(result.current.isLoading).toBe(true)
    await act(() => vi.advanceTimersByTimeAsync(3_000))

    expect(result.current.isLoading).toBe(false)
    expect(result.current.lines['qemu/100']).toEqual([point])
    expect(load).toHaveBeenCalledTimes(2)
  })
})
