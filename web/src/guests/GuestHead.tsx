// The column headers of the guest table.

import { SortHeader } from '../shared/sorting/SortHeader'
import { directionOf } from '../shared/sorting/sorting'
import type { GuestColumn, GuestSorting } from './sortGuests'

export interface GuestSort {
  sorting: GuestSorting | null
  onSort: (column: GuestColumn) => void
}

const COLUMNS: { label: string; column?: GuestColumn }[] = [
  { label: 'Naam', column: 'name' },
  { label: 'Status' },
  { label: 'Processor', column: 'cpu' },
  { label: 'Geheugen', column: 'memory' },
  { label: 'Schijf', column: 'disk' },
  { label: 'Verkeer', column: 'traffic' },
  { label: '' },
]

/** Without `sort`, as on a screen on the wall, the headings are only text. */
export function GuestHead({ sort }: { sort?: GuestSort }) {
  return (
    <thead>
      <tr>
        {COLUMNS.map(({ label, column }) => (sort && column
          ? <SortHeader key={label} label={label} direction={directionOf(column, sort.sorting)} onSort={() => sort.onSort(column)} />
          : <th key={label}>{label}</th>))}
      </tr>
    </thead>
  )
}
