import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import type { HistoryLoader, HistoryPoint } from './history'
import { HistoryChart } from './HistoryChart'
import { HistoryProvider } from './HistoryContext'

function pointsEndingNow(count: number): HistoryPoint[] {
  const now = Math.floor(Date.now() / 1000)
  return Array.from({ length: count }, (_, index) => ({
    time: now - (count - index) * 60,
    cpu: 0.2,
    memory: 0.5,
    storage: 0.3,
    downloadBitsPerSecond: 1_000_000,
    uploadBitsPerSecond: 500_000,
    guestsRunning: 3,
  }))
}

function renderChart(loader: HistoryLoader) {
  render(<HistoryProvider loader={loader}><HistoryChart siteId="homelab" /></HistoryProvider>)
}

describe('HistoryChart', () => {
  it('draws the processor line for the last 24 hours', async () => {
    const loader = vi.fn(async () => pointsEndingNow(10))
    renderChart(loader)
    expect(await screen.findByRole('img', { name: 'Processor, laatste 24 uur' })).toBeTruthy()
    expect(loader).toHaveBeenCalledWith('homelab', 24)
  })

  it('switches to traffic and to a week', async () => {
    const loader = vi.fn(async () => pointsEndingNow(10))
    renderChart(loader)
    await userEvent.click(await screen.findByRole('button', { name: 'Verkeer' }))
    await userEvent.click(screen.getByRole('button', { name: '7 dagen' }))
    expect(await screen.findByRole('img', { name: 'Verkeer, laatste 168 uur' })).toBeTruthy()
    expect(loader).toHaveBeenCalledWith('homelab', 168)
  })

  it('explains when there are too few measurements', async () => {
    renderChart(async () => [])
    expect(await screen.findByText(/Nog niet genoeg metingen/)).toBeTruthy()
  })

  it('says so when the history cannot be loaded', async () => {
    renderChart(async () => { throw new Error('boem') })
    expect(await screen.findByText(/kon niet worden opgehaald/)).toBeTruthy()
  })
})
