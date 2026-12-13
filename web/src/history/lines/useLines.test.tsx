import { act, renderHook } from '@testing-library/react'
import type { ReactNode } from 'react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import type { LinePoint, LinesLoader } from '../history'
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

describe('useLines while the choice changes', () => {
  const lines: Record<string, LinePoint[]> = { 'qemu/100': [point as LinePoint], 'qemu/101': [point as LinePoint] }
  const setup = (load: LinesLoader) => {
    const wrapper = ({ children }: { children: ReactNode }) => <HistoryProvider loader={async () => []} linesLoader={load}>{children}</HistoryProvider>
    return renderHook(({ ids }) => useLines('school', 'day', ids), { wrapper, initialProps: { ids: ['qemu/100', 'qemu/101'] } })
  }

  it('does not ask again for the same lines in another order', async () => {
    const load = vi.fn<LinesLoader>().mockResolvedValue(lines)
    const { rerender } = setup(load)
    await act(async () => rerender({ ids: ['qemu/101', 'qemu/100'] }))
    expect(load).toHaveBeenCalledTimes(1)
  })

  it('keeps showing the lines it has while another is fetched', async () => {
    const load = vi.fn<LinesLoader>().mockResolvedValueOnce(lines).mockReturnValue(new Promise(() => {}))
    const { result, rerender } = setup(load)
    await act(async () => {})
    await act(async () => rerender({ ids: ['qemu/100', 'qemu/102'] }))
    expect(result.current.lines['qemu/100']).toEqual([point])
    expect(result.current.isLoading).toBe(true)
  })
})
