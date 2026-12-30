// A column header that sorts.

import { SortIcon } from './SortIcon'
import type { SortDirection } from './sorting'
import './sorting.css'

interface SortHeaderProps {
  label: string
  direction?: SortDirection
  onSort: () => void
}

/** A column heading that sorts its table. */
export function SortHeader({ label, direction, onSort }: SortHeaderProps) {
  return (
    <th aria-sort={direction}>
      <button type="button" className="quiet small sort-header" onClick={onSort}>
        {label}<SortIcon direction={direction} />
      </button>
    </th>
  )
}
