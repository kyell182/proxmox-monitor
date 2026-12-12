import type { BoxProblem, MapNode } from '../mapTypes'

/** The colour of a box on the overview in the corner, so trouble stands out there too. */
export function minimapColor(node: MapNode): string {
  if (node.type === 'guestGroup') return 'var(--line)'
  const data = node.data as { problem?: BoxProblem | null; status?: string; isOnline?: boolean }
  if (data.problem) return data.problem.severity === 'error' ? 'var(--danger)' : 'var(--warn)'
  return data.status === 'stopped' || data.isOnline === false ? 'var(--neutral-line)' : 'var(--accent)'
}
