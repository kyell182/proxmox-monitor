// The order of the guest table.

import type { Sorting } from '../shared/sorting/sorting'
import type { Guest } from '../sites/site'

export type GuestColumn = 'name' | 'cpu' | 'memory' | 'disk' | 'traffic'

export type GuestSorting = Sorting<GuestColumn>

/** What a column sorts on; null where there is nothing to measure. */
function figure(guest: Guest, column: Exclude<GuestColumn, 'name'>): number | null {
  if (column === 'disk') return guest.disk > 0 ? guest.disk : null
  if (guest.status !== 'running') return null
  return column === 'traffic' ? guest.downloadBitsPerSecond + guest.uploadBitsPerSecond : guest[column]
}

const byName = (first: Guest, second: Guest) => first.name.localeCompare(second.name, undefined, { numeric: true })

/** Names from A to Z and figures from high to low, or the other way round; what was not measured stays last. */
export function sortGuests(guests: Guest[], sorting: GuestSorting | null): Guest[] {
  if (!sorting) return guests
  const { column } = sorting
  const direction = sorting.isReversed ? -1 : 1
  return [...guests].sort((first, second) => {
    if (column === 'name') return byName(first, second) * direction
    const one = figure(first, column)
    const two = figure(second, column)
    if (one === null || two === null) return Number(one === null) - Number(two === null) || byName(first, second)
    return (two - one || byName(first, second)) * direction
  })
}
