import type { SortDirection } from './compareRows'

/** Two arrowheads in every column that can sort; the one in use lights up. */
export function SortIcon({ direction }: { direction?: SortDirection }) {
  const classOf = (own: SortDirection) => (direction === own ? 'sort-icon__on' : undefined)
  return (
    <svg className="sort-icon" viewBox="0 0 10 14" aria-hidden="true">
      <path className={classOf('ascending')} d="M5 1 9 6H1z" />
      <path className={classOf('descending')} d="M5 13 1 8h8z" />
    </svg>
  )
}
