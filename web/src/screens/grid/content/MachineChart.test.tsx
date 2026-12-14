import { cleanup, render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it } from 'vitest'
import { HistoryProvider } from '../../../history/HistoryContext'
import type { Site } from '../../../sites/site'
import type { Block } from '../../screen'
import { ChartBlock } from './ChartBlock'

afterEach(cleanup)

const guest = (id: string, name: string, tags: string[]) => ({ id, name, tags, cores: 1, memoryBytes: 1024 })
const site = { id: 'thuis', nodes: [], storage: [], guests: [guest('lxc/100', 'web', ['klas']), guest('lxc/101', 'db', [])] } as unknown as Site
const block = { kind: 'history', metric: 'cpu', period: 'day', guestIds: [], guestTags: ['klas'] } as unknown as Block

describe('ChartBlock', () => {
  it('draws a line per picked machine instead of the total', async () => {
    const asked: string[][] = []
    const load = async (_site: string, _timeframe: string, subjects: string[]) => {
      asked.push(subjects)
      return {}
    }
    render(
      <HistoryProvider loader={async () => []} linesLoader={load}>
        <ChartBlock site={site} block={block} />
      </HistoryProvider>,
    )
    expect(await screen.findByText(/web/)).toBeTruthy()
    expect(screen.queryByText(/db/)).toBeNull()
    expect(asked[0]).toEqual(['lxc/100'])
  })
})
