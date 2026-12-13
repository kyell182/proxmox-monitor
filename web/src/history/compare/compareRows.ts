import type { ChartLine } from '../chart/chartLine'
import { summarize, type SeriesStats } from '../chart/chartStats'

export type SortDirection = 'ascending' | 'descending'

export type SortColumn = 'name' | 'latest' | 'average' | 'peak'

export interface CompareRow {
  id: string
  name: string
  /** One per line of this part: traffic has a download and an upload line. */
  stats: (SeriesStats | null)[]
}

export interface Sorting {
  column: SortColumn
  isReversed: boolean
}

/** Clicking the column that already sorts the table turns the order around. */
export function nextSorting(current: Sorting, column: SortColumn): Sorting {
  return { column, isReversed: current.column === column && !current.isReversed }
}

export function compareRow(id: string, name: string, lines: ChartLine[]): CompareRow {
  return { id, name, stats: lines.map((line) => summarize(line.samples)) }
}

const isMeasured = (row: CompareRow) => row.stats.some((stats) => stats)

function weight(row: CompareRow, column: keyof SeriesStats): number {
  return row.stats.reduce((sum, stats) => sum + (stats?.[column] ?? 0), 0)
}

/** Names from A to Z and figures from high to low, or the other way round; what was not measured stays last. */
export function sortRows(rows: CompareRow[], { column, isReversed }: Sorting): CompareRow[] {
  const direction = isReversed ? -1 : 1
  return [...rows].sort((first, second) => {
    if (isMeasured(first) !== isMeasured(second)) return isMeasured(first) ? -1 : 1
    const byName = first.name.localeCompare(second.name)
    // Equal figures go by name, or they would swap places at every new measurement.
    const order = column === 'name' ? byName : weight(second, column) - weight(first, column) || byName
    return order * direction
  })
}
