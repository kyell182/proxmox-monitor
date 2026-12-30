import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { useState } from 'react'
import { describe, expect, it } from 'vitest'
import { METRICS } from '../metrics'
import { CompareTable } from './CompareTable'
import { nextSorting } from '../../shared/sorting/sorting'
import { sortRows, type CompareRow, type Sorting } from './compareRows'

const row = (name: string, average: number, peak: number): CompareRow => ({ id: name, name, stats: [{ latest: 0, average, peak }] })

const ROWS = [row('web', 0.2, 0.3), row('db', 0.1, 0.9)]

function Table() {
  const [sorting, setSorting] = useState<Sorting>({ column: 'average', isReversed: false })
  return <CompareTable rows={sortRows(ROWS, sorting)} metric={METRICS[0]} sorting={sorting} onSort={(column) => setSorting(nextSorting(sorting, column))} />
}

const names = () => screen.getAllByRole('row').slice(1).map((item) => item.querySelector('strong')?.textContent)

describe('CompareTable', () => {
  it('sorts on the clicked column and turns around on a second click', async () => {
    render(<Table />)
    expect(names()).toEqual(['web', 'db'])
    await userEvent.click(screen.getByRole('button', { name: /Piek/ }))
    expect(names()).toEqual(['db', 'web'])
    await userEvent.click(screen.getByRole('button', { name: /Piek/ }))
    expect(names()).toEqual(['web', 'db'])
  })
})
