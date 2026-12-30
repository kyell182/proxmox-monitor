// A sortable table next to the separate graphs.

import type { SeriesStats } from '../chart/chartStats'
import { SortHeader } from '../../shared/sorting/SortHeader'
import { directionOf } from '../../shared/sorting/sorting'
import { loadTone } from '../lines/summary/loadTone'
import type { Metric } from '../metrics'
import type { CompareRow, SortColumn, Sorting } from './compareRows'

const COLUMNS: { value: SortColumn; label: string }[] = [
  { value: 'name', label: 'Naam' },
  { value: 'latest', label: 'Nu' },
  { value: 'average', label: 'Gemiddeld' },
  { value: 'peak', label: 'Piek' },
]

interface CompareTableProps {
  rows: CompareRow[]
  metric: Metric
  sorting: Sorting
  onSort: (column: SortColumn) => void
}

function Cell({ row, column, metric }: { row: CompareRow; column: keyof SeriesStats; metric: Metric }) {
  const arrows = row.stats.length > 1 ? ['↓ ', '↑ '] : ['']
  return (
    <td>
      {row.stats.map((stats, index) => (
        <span key={index} className={`compare-table__value ${stats ? loadTone(metric, stats[column]).className : ''}`}>
          {stats ? `${arrows[index]}${metric.format(stats[column])}` : '–'}
        </span>
      ))}
    </td>
  )
}

/** Every part in one table, to see which stands out without going through all the charts. */
export function CompareTable({ rows, metric, sorting, onSort }: CompareTableProps) {
  return (
    <div className="table-scroll">
      <table className="guest-table compare-table">
        <thead>
          <tr>
            {COLUMNS.map(({ value, label }) => (
              <SortHeader key={value} label={label} direction={directionOf(value, sorting)} onSort={() => onSort(value)} />
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row.id}>
              <td><strong>{row.name}</strong></td>
              <Cell row={row} column="latest" metric={metric} />
              <Cell row={row} column="average" metric={metric} />
              <Cell row={row} column="peak" metric={metric} />
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
