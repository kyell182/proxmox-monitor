import { fireEvent, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import type { Site } from '../sites/site'
import type { HistoryLoader, HistoryPoint, LinesLoader } from './history'
import { HistoryChart } from './HistoryChart'
import { HistoryProvider } from './HistoryContext'

const GIB = 1024 ** 3

const SITE: Site = {
  id: 'homelab', name: 'Thuis', agentOnline: true, secondsSinceReport: 0, storage: [], bridges: [], flows: [], attention: [],
  nodes: [{ name: 'pve', isOnline: true, uptimeSeconds: 60, cpu: 0.2, memory: 0.5, threads: 8, memoryBytes: 16 * GIB }],
  guests: [{ id: 'lxc/100', name: 'web-01', kind: 'container', node: 'pve', status: 'running', cpu: 0.1, memory: 0.25, disk: 0, downloadBitsPerSecond: 0, uploadBitsPerSecond: 0, alwaysOn: false, nics: [], tags: [], uptimeSeconds: 60, cores: 2, memoryBytes: 2 * GIB }],
}

function pointsEndingNow(count: number): HistoryPoint[] {
  const now = Math.floor(Date.now() / 1000)
  return Array.from({ length: count }, (_, index) => ({
    time: now - (count - index) * 60,
    cpu: 0.2,
    memory: 0.5,
    storage: 0.3,
    downloadBitsPerSecond: 1_000_000,
    uploadBitsPerSecond: 500_000,
  }))
}

const guestLines: LinesLoader = async () => ({
  'lxc/100': pointsEndingNow(10).map((point) => ({ ...point, memory: 0.25 })),
})

function renderChart(loader: HistoryLoader, linesLoader: LinesLoader = guestLines, isFixed = false) {
  render(<HistoryProvider loader={loader} linesLoader={linesLoader}><HistoryChart site={SITE} isFixed={isFixed} /></HistoryProvider>)
}

const tenPoints = async () => pointsEndingNow(10)

afterEach(() => localStorage.clear())

describe('HistoryChart', () => {
  it('draws the processor line for the last 24 hours', async () => {
    const loader = vi.fn(tenPoints)
    renderChart(loader)
    expect(await screen.findByRole('img', { name: 'Processor, laatste dag' })).toBeTruthy()
    expect(loader).toHaveBeenCalledWith('homelab', 'day')
  })

  it('switches to traffic and to a week', async () => {
    const loader = vi.fn(tenPoints)
    renderChart(loader)
    await userEvent.click(await screen.findByRole('button', { name: 'Verkeer' }))
    await userEvent.click(screen.getByRole('button', { name: 'Week' }))
    expect(await screen.findByRole('img', { name: 'Verkeer, laatste week' })).toBeTruthy()
    expect(loader).toHaveBeenCalledWith('homelab', 'week')
  })

  it('says what the location has in total', async () => {
    renderChart(tenPoints)
    expect(await screen.findByText('In totaal 8 threads')).toBeTruthy()
    await userEvent.click(screen.getByRole('button', { name: 'Geheugen' }))
    expect(screen.getByText('In totaal 16 GB geheugen')).toBeTruthy()
    expect(await screen.findByText('8 GB van 16 GB')).toBeTruthy()
  })

  it('adds the line of one machine, and only then asks for it', async () => {
    const linesLoader = vi.fn(guestLines)
    renderChart(tenPoints, linesLoader)
    await userEvent.click(await screen.findByRole('button', { name: 'Geheugen' }))
    expect(linesLoader).not.toHaveBeenCalled()
    await userEvent.click(screen.getByRole('button', { name: 'web-01' }))
    expect(await screen.findByText('512 MB van 2 GB · zelf 25%')).toBeTruthy()
    expect(linesLoader).toHaveBeenCalledWith('homelab', 'day', ['lxc/100'])
  })

  it('offers waiting for the disk next to the processor total', async () => {
    renderChart(async () => pointsEndingNow(10).map((point) => ({ ...point, ioWait: 0.3 })))
    await userEvent.click(await screen.findByRole('button', { name: 'Wachten op schijf' }))
    // Now, on average and at its highest.
    expect(await screen.findAllByText('30%', { selector: 'dd' })).toHaveLength(3)
  })

  it('gives every machine a chart of its own, under the total', async () => {
    renderChart(tenPoints)
    await userEvent.click(await screen.findByRole('button', { name: 'Apart' }))
    expect(await screen.findByRole('img', { name: 'Processor van web-01, laatste dag' })).toBeTruthy()
    expect(screen.getByRole('img', { name: 'Processor van Totaal, laatste dag' })).toBeTruthy()
  })

  it('shows an own period and says when it is wrong', async () => {
    const loader = vi.fn(tenPoints)
    renderChart(loader)
    await userEvent.click(await screen.findByRole('button', { name: 'Eigen periode' }))
    const [from, to] = [screen.getByLabelText('Van'), screen.getByLabelText('Tot')]
    fireEvent.change(to, { target: { value: '2000-01-01T00:00' } })
    await userEvent.click(screen.getByRole('button', { name: 'Toon' }))
    expect(screen.getByRole('alert').textContent).toMatch(/einde/)
    const local = (secondsAgo: number) => {
      const date = new Date(Date.now() - secondsAgo * 1000)
      return new Date(date.getTime() - date.getTimezoneOffset() * 60_000).toISOString().slice(0, 16)
    }
    fireEvent.change(from, { target: { value: local(3 * 24 * 3600) } })
    fireEvent.change(to, { target: { value: local(0) } })
    await userEvent.click(screen.getByRole('button', { name: 'Toon' }))
    expect(await screen.findByRole('img', { name: 'Processor, eigen periode' })).toBeTruthy()
    expect(loader).toHaveBeenCalledWith('homelab', 'week')
  })

  it('zooms out with the button and by double clicking', async () => {
    renderChart(vi.fn(tenPoints))
    await userEvent.click(await screen.findByRole('button', { name: 'Uitzoomen' }))
    const chart = await screen.findByRole('img', { name: 'Processor, eigen periode' })
    await userEvent.click(screen.getByRole('button', { name: '← Terug' }))
    expect(await screen.findByRole('img', { name: 'Processor, laatste dag' })).toBeTruthy()
    expect(chart).toBeTruthy()
    fireEvent.doubleClick(screen.getByRole('img', { name: 'Processor, laatste dag' }))
    expect(await screen.findByRole('img', { name: 'Processor, eigen periode' })).toBeTruthy()
  })

  it('zooms in by dragging across the chart, and goes back', async () => {
    renderChart(async () => pointsEndingNow(200))
    const plot = (await screen.findByRole('img', { name: 'Processor, laatste dag' })).parentElement!
    plot.getBoundingClientRect = () => ({ left: 0, width: 1000 }) as DOMRect
    const mouse = { pointerType: 'mouse', button: 0, pointerId: 1 }
    fireEvent.pointerDown(plot, { ...mouse, clientX: 900 })
    fireEvent.pointerMove(plot, { ...mouse, clientX: 1000 })
    fireEvent.pointerUp(plot, { ...mouse, clientX: 1000 })
    expect(await screen.findByRole('img', { name: 'Processor, eigen periode' })).toBeTruthy()
    await userEvent.click(screen.getByRole('button', { name: '← Terug' }))
    expect(await screen.findByRole('img', { name: 'Processor, laatste dag' })).toBeTruthy()
  })

  it('has no switches on a screen', async () => {
    renderChart(tenPoints, guestLines, true)
    expect(await screen.findByRole('img', { name: 'Processor, laatste dag' })).toBeTruthy()
    expect(screen.queryByRole('button', { name: 'web-01' })).toBeNull()
  })

  it('explains when there are too few measurements', async () => {
    renderChart(async () => [])
    expect(await screen.findByText(/nog geen metingen/)).toBeTruthy()
  })

  it('says so when the history cannot be loaded', async () => {
    renderChart(async () => { throw new Error('boem') })
    expect(await screen.findByText(/kon niet worden opgehaald/)).toBeTruthy()
  })
})
