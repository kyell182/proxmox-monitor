// The problems on an info card.

import type { BoxProblem } from '../mapTypes'

export function CardProblems({ problem }: { problem: BoxProblem | null }) {
  if (!problem) return null
  return (
    <ul className={`map-card__problems map-card__problems--${problem.severity}`}>
      {problem.notes.map((note) => (
        <li key={note.title}>
          <strong>{note.title}</strong>
          <span>{note.advice}</span>
        </li>
      ))}
    </ul>
  )
}
