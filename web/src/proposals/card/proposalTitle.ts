// The title of a proposal card.

import type { Proposal } from '../proposalsApi'

const ACTION = 'Actie'
const MAX_NAMES = 2

/** What happens and to what, in one line, and the rows that are left to show under it. */
export function summarize({ changes, names }: Proposal): { title: string; rows: [string, string][] } {
  const action = changes.find(([label]) => label === ACTION)?.[1] ?? 'voorstel'
  const what = action.charAt(0).toUpperCase() + action.slice(1)
  const whom = names.length > MAX_NAMES ? `${names.length} machines` : names.join(', ')
  // The name of an alert rule is already part of the action.
  const title = action.includes(whom) ? what : `${what} · ${whom}`
  return { title, rows: changes.filter(([label]) => label !== ACTION) }
}
