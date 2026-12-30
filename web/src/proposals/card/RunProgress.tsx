// How far a running proposal is.

import type { Proposal } from '../proposalsApi'
import { ElapsedTime } from './ElapsedTime'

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

/** Finished machines plus the finished steps of those being made, and the part that is being worked on. */
function Bar({ total, finished, current, steps }: { total: number; finished: number; current: number[]; steps: number }) {
  const parts = Math.max(steps, 1)
  const done = current.reduce((sum, at) => sum + Math.max(at, 0) / parts, finished)
  // The part of the current steps moves, to show that it is busy.
  return (
    <div className="proposal__bar" aria-hidden="true">
      <span style={{ width: `${(done / total) * 100}%` }} />
      <span className="proposal__bar-busy" style={{ width: `${(current.length / parts / total) * 100}%` }} />
    </div>
  )
}

/** Which machines are being worked on, at which step, and which still wait; finished ones are listed above. */
export function RunProgress({ proposal: { names, results, busy = {}, steps = [], startedAt } }: { proposal: Proposal }) {
  const finished = new Set(results.map((result) => result.name))
  const open = names.filter((name) => !finished.has(name))
  if (open.length === 0) return null
  // Just approved, the server has not told yet which machine it took first.
  const working = open.filter((name) => name in busy)
  const shown = working.length ? working : open.slice(0, 1)
  const waiting = open.filter((name) => !shown.includes(name))
  const count = shown.length > 1 ? `${results.length} van ${names.length} klaar, ${shown.length} tegelijk bezig` : `${results.length + 1} van ${names.length}`
  return (
    <div className="proposal__progress">
      <div className="proposal__progress" role="status">
        <Bar total={names.length} finished={results.length} current={shown.map((name) => steps.indexOf(busy[name]))} steps={steps.length} />
        {shown.length > 1 && <p>{count}:</p>}
        {shown.map((name) => (
          <p key={name}>{shown.length === 1 && `${count}: `}<strong>{name}</strong> — {busy[name] || 'Bezig'}…</p>
        ))}
        {shown.length === 1 && steps.length > 0 && <Steps steps={steps} current={steps.indexOf(busy[shown[0]])} />}
        {waiting.length > 0 && <p className="muted">Wacht nog: {waiting.join(', ')}</p>}
      </div>
      {startedAt ? <ElapsedTime since={startedAt} /> : null}
    </div>
  )
}
