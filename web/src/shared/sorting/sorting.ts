// The order of a sortable table.

export type SortDirection = 'ascending' | 'descending'

export interface Sorting<Column extends string> {
  column: Column
  isReversed: boolean
}

/** Clicking the column that already sorts the table turns the order around. */
export function nextSorting<Column extends string>(current: Sorting<Column> | null, column: Column): Sorting<Column> {
  return { column, isReversed: current?.column === column && !current.isReversed }
}

/** Which way a column runs; nothing when another one sorts the table. Names start from A, figures from high. */
export function directionOf<Column extends string>(column: Column, sorting: Sorting<Column> | null): SortDirection | undefined {
  if (sorting?.column !== column) return undefined
  return (column === 'name') === sorting.isReversed ? 'descending' : 'ascending'
}
