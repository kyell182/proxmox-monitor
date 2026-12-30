import { describe, expect, it } from 'vitest'
import type { CompareRow } from './compareRows'
import { nextSorting } from '../../shared/sorting/sorting'
import { sortRows } from './compareRows'

const row = (name: string, average: number | null): CompareRow => ({
  id: name,
  name,
  stats: [average === null ? null : { latest: average, average, peak: average }],
})

const names = (rows: CompareRow[]) => rows.map((item) => item.name)

describe('the comparison of parts', () => {
  const rows = [row('web', 0.1), row('off', null), row('db', 0.5), row('idle', 0)]

  it('puts the busiest first and what was not measured last', () => {
    expect(names(sortRows(rows, { column: 'average', isReversed: false }))).toEqual(['db', 'web', 'idle', 'off'])
  })

  it('turns around on a second click, with the unmeasured still last', () => {
    const sorting = nextSorting({ column: 'average', isReversed: false }, 'average')
    expect(names(sortRows(rows, sorting))).toEqual(['idle', 'web', 'db', 'off'])
    expect(nextSorting(sorting, 'name')).toEqual({ column: 'name', isReversed: false })
  })
})
