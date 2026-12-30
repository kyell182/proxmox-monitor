// Tasks of Proxmox that failed lately.

import type { FailedTask } from './hardware'

export function FailedTasks({ tasks }: { tasks: FailedTask[] }) {
  return (
    <section className="card">
      <h2>Mislukte taken van de laatste 7 dagen</h2>
      {tasks.length === 0 && <p className="muted">Geen.</p>}
      <ul>
        {tasks.map((task) => (
          <li key={`${task.node}-${task.kind}-${task.target}-${task.startedAt}`} className="list-row">
            <strong>{task.kind}{task.target && ` ${task.target}`}</strong>
            <span className="muted">{new Date(task.startedAt * 1000).toLocaleString('nl-BE')}</span>
            {task.redoneAt && <span className="chip chip--accent">daarna gelukt op {new Date(task.redoneAt * 1000).toLocaleString('nl-BE')}</span>}
            <span className="hardware__line">{task.message}</span>
          </li>
        ))}
      </ul>
    </section>
  )
}
