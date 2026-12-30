// A row of tabs that also works with the arrow keys.

import type { KeyboardEvent } from 'react'
import './tabs.css'

interface Props<Id extends string> {
  tabs: readonly { id: Id; label: string }[]
  active: Id
  onChoose: (tab: Id) => void
}

export function Tabs<Id extends string>({ tabs, active, onChoose }: Props<Id>) {
  /** Arrows walk the tabs and Home and End jump, as screen reader users expect of tabs. */
  function walk(event: KeyboardEvent<HTMLDivElement>) {
    const here = tabs.findIndex((tab) => tab.id === active)
    const steps: Record<string, number> = { ArrowRight: here + 1, ArrowLeft: here - 1, Home: 0, End: tabs.length - 1 }
    if (!(event.key in steps)) return
    event.preventDefault()
    const next = (steps[event.key] + tabs.length) % tabs.length
    onChoose(tabs[next].id)
    event.currentTarget.querySelectorAll<HTMLButtonElement>('[role="tab"]')[next]?.focus()
  }

  return (
    <div className="tabs" role="tablist" onKeyDown={walk}>
      {tabs.map(({ id, label }) => (
        <button key={id} type="button" role="tab" aria-selected={id === active} tabIndex={id === active ? 0 : -1}
          onClick={() => onChoose(id)}>{label}</button>
      ))}
    </div>
  )
}
