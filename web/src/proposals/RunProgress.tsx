import type { Proposal } from './proposalsApi'

/** Which machine is being worked on and which still wait; finished ones are listed with their result above. */
export function RunProgress({ proposal: { names, results, step } }: { proposal: Proposal }) {
  const [current, ...waiting] = names.slice(results.length)
  if (!current) return null
  return (
    <div className="proposal__progress" role="status">
      <progress max={names.length} value={results.length} aria-label="Voortgang" />
      <p>
        {results.length + 1} van {names.length}: <strong>{current}</strong> — {step || 'Bezig'}…
      </p>
      {waiting.length > 0 && <p className="muted">Wacht nog: {waiting.join(', ')}</p>}
    </div>
  )
}
