// The count of problems on a box.

import type { BoxProblem } from '../mapTypes'

export function ProblemBadge({ problem }: { problem: BoxProblem | null }) {
  if (!problem) return null
  const text = problem.notes.map((note) => note.title).join('. ')
  return (
    <span className={`map-problem map-problem--${problem.severity}`} aria-label={text}>
      {problem.notes.length}
    </span>
  )
}
