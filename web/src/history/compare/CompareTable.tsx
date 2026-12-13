import type { SeriesStats } from '../chart/chartStats'
import { loadTone } from '../lines/summary/loadTone'
import type { Metric } from '../metrics'
import type { CompareRow, SortColumn, SortDirection, Sorting } from './compareRows'
import { SortIcon } from './SortIcon'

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

/** Which way the column that sorts the table runs. */
function directionOf(column: SortColumn, { isReversed }: Sorting): SortDirection {
  return (column === 'name') === isReversed ? 'descending' : 'ascending'
}

/** Every part in one table, to see which stands out without going through all the charts. */
export function CompareTable({ rows, metric, sorting, onSort }: CompareTableProps) {
  return (
    <div className="table-scroll">
      <table className="guest-table compare-table">
        <thead>
          <tr>
            {COLUMNS.map(({ value, label }) => {
              const direction = sorting.column === value ? directionOf(value, sorting) : undefined
              return (
                <th key={value} aria-sort={direction}>
                  <button type="button" className="quiet small" title="Sorteren; nog eens klikken draait de volgorde om" onClick={() => onSort(value)}>
                    {label}<SortIcon direction={direction} />
                  </button>
                </th>
              )
            })}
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
