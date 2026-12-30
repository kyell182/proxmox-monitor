// Switching lines on and off.

import { useState } from 'react'
import { lineClass, seriesStyle } from '../../chart/chartLine'
import type { Subject } from '../subjects'
import { matching } from './crowd'
import { SearchField } from './SearchField'
import type { Slots } from './selection'
import { byName, GROUPS, Toggle } from './Toggle'
import './pick.css'

export interface PickProps {
  subjects: Subject[]
  slots: Slots
  onToggle: (id: string) => void
  onSetMany: (ids: string[], isOn: boolean) => void
}

function Choice({ subject, slots, onToggle }: { subject: Subject } & Pick<PickProps, 'slots' | 'onToggle'>) {
  const slot = slots.indexOf(subject.id)
  return (
    <li>
      <label>
        <input type="checkbox" checked={slot >= 0} onChange={() => onToggle(subject.id)} />
        <span className={slot >= 0 ? lineClass('history-chart__key', { slot, isDashed: false }) : ''} style={seriesStyle(slot)}>{subject.label}</span>
      </label>
    </li>
  )
}

/** One kind of subject in the list, with a button for all of them at once. */
function Section({ label, subjects, slots, onToggle, onSetMany }: { label: string } & PickProps) {
  const ids = subjects.map((subject) => subject.id)
  return (
    <section className="line-picker__section" aria-label={label}>
      <header>
        <span className="muted">{label}</span>
        <button type="button" className="quiet small" onClick={() => onSetMany(ids, true)}>alles aan</button>
        <button type="button" className="quiet small" onClick={() => onSetMany(ids, false)}>alles uit</button>
      </header>
      <ul>
        {subjects.map((subject) => <Choice key={subject.id} subject={subject} slots={slots} onToggle={onToggle} />)}
      </ul>
    </section>
  )
}

/** More switches than this would bury the chart; the list shows what is on anyway. */
const MOST_SWITCHES = 12

/** For a location with many machines: what is on as switches, everything else in a list to tick. */
export function LinePicker(props: PickProps) {
  const [query, setQuery] = useState('')
  const sorted = [...props.subjects].sort(byName)
  const chosen = sorted.filter((subject) => props.slots.includes(subject.id))
  const found = matching(sorted, query)
  return (
    <div className="line-toggles">
      <div className="actions" role="group" aria-label="Gekozen lijnen">
        {chosen.length <= MOST_SWITCHES && chosen.map((subject) => <Toggle key={subject.id} subject={subject} slots={props.slots} onToggle={props.onToggle} />)}
      </div>
      <details className="line-picker">
        <summary>Lijnen kiezen ({chosen.length} van {sorted.length} aan)</summary>
        <SearchField value={query} onChange={setQuery} count={sorted.length} />
        <div className="line-picker__list">
          {GROUPS.map(({ group, label }) => {
            const inGroup = found.filter((subject) => subject.group === group)
            return inGroup.length > 0 && <Section key={group} {...props} label={label} subjects={inGroup} />
          })}
        </div>
      </details>
    </div>
  )
}
