import type { Proposal } from './proposalsApi'

/** How far the whole series is, between 0 and 1: finished machines plus the finished steps of the current one. */
function share(machines: number, finished: number, stepsDone: number, steps: number): number {
  return (finished + (steps ? stepsDone / steps : 0)) / machines
}

function Steps({ steps, current }: { steps: string[]; current: number }) {
  return (
    <ol className="proposal__steps">
      {steps.map((name, index) => {
        const state = index < current ? 'done' : index === current ? 'busy' : 'todo'
        return (
          <li key={name} className={`proposal__step proposal__step--${state}`} aria-current={state === 'busy' ? 'step' : undefined}>
            <span aria-hidden="true">{state === 'done' ? '✓' : index + 1}</span>
            {name}
          </li>
        )
      })}
    </ol>
  )
}

/** Which machine is being worked on, at which step, and which still wait; finished ones are listed above. */
export function RunProgress({ proposal: { names, results, step, steps = [] } }: { proposal: Proposal }) {
  const [current, ...waiting] = names.slice(results.length)
  if (!current) return null
  const at = steps.indexOf(step ?? '')
  const done = share(names.length, results.length, Math.max(at, 0), steps.length)
  // The part of the current step moves, to show that it is busy.
  const busy = 1 / (names.length * Math.max(steps.length, 1))
  return (
    <div className="proposal__progress" role="status">
      <div className="proposal__bar" aria-hidden="true">
        <span style={{ width: `${done * 100}%` }} />
        <span className="proposal__bar-busy" style={{ width: `${busy * 100}%` }} />
      </div>
      <p>
        {results.length + 1} van {names.length}: <strong>{current}</strong> — {step || 'Bezig'}…
      </p>
      {steps.length > 0 && <Steps steps={steps} current={at} />}
      {waiting.length > 0 && <p className="muted">Wacht nog: {waiting.join(', ')}</p>}
    </div>
  )
}
