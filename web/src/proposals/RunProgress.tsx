import type { Proposal } from './proposalsApi'

/** Which machine is being worked on and which still wait; finished ones are listed with their result above. */
export function RunProgress({ proposal: { names, results, step } }: { proposal: Proposal }) {
  const [current, ...waiting] = names.slice(results.length)
  if (!current) return null
  return (
    <div className="proposal__progress" role="status">
      {/* The finished machines are filled; the part of the current one moves, to show that it is busy. */}
      <div className="proposal__bar" aria-hidden="true">
        <span style={{ width: `${(results.length / names.length) * 100}%` }} />
        <span className="proposal__bar-busy" style={{ width: `${100 / names.length}%` }} />
      </div>
      <p>
        {results.length + 1} van {names.length}: <strong>{current}</strong> — {step || 'Bezig'}…
      </p>
      {waiting.length > 0 && <p className="muted">Wacht nog: {waiting.join(', ')}</p>}
    </div>
  )
}
