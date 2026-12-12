import { useState } from 'react'
import { lineClass } from '../chart/chartLine'
import { CROWD, matching } from './crowd'
import { SearchField } from './SearchField'
import { SLOT_COUNT, type Slots } from './selection'
import type { Subject } from './subjects'

const GROUPS: { group: Subject['group']; label: string }[] = [
  { group: 'total', label: 'Alles samen' },
  { group: 'node', label: 'Servers' },
  { group: 'guest', label: "VM's en containers" },
  { group: 'storage', label: 'Opslag' },
]

interface LineTogglesProps {
  /** In the order in which a long group is cut off: the busiest first. */
  subjects: Subject[]
  slots: Slots
  onToggle: (id: string) => void
}

type PickProps = Omit<LineTogglesProps, 'subjects'>

function Toggle({ subject, slots, onToggle }: { subject: Subject } & PickProps) {
  const slot = slots.indexOf(subject.id)
  const isOn = slot >= 0
  const isFull = !isOn && !slots.includes(null)
  return (
    <button
      type="button"
      className={`small line-toggle ${isOn ? lineClass('line-toggle--on', { slot, isDashed: false }) : ''}`}
      aria-pressed={isOn}
      disabled={isFull}
      title={isFull ? `Zet eerst een lijn uit: er kunnen er ${SLOT_COUNT} tegelijk` : undefined}
      onClick={() => onToggle(subject.id)}
    >
      {subject.label}
    </button>
  )
}

/** A long group shows what is switched on plus the first matches; the search field finds the rest. */
function Group({ label, subjects, slots, onToggle }: { label: string } & LineTogglesProps) {
  const [query, setQuery] = useState('')
  const found = matching(subjects, query)
  const shown = subjects.filter((subject) => slots.includes(subject.id) || found.slice(0, CROWD).includes(subject))
  const hidden = found.filter((subject) => !shown.includes(subject)).length
  return (
    <div className="actions" role="group" aria-label={label}>
      <span className="muted line-toggles__label">{label}</span>
      {subjects.length > CROWD && <SearchField value={query} onChange={setQuery} count={subjects.length} />}
      {shown.map((subject) => <Toggle key={subject.id} subject={subject} slots={slots} onToggle={onToggle} />)}
      {hidden > 0 && <span className="muted">en nog {hidden}</span>}
    </div>
  )
}

export function LineToggles({ subjects, slots, onToggle }: LineTogglesProps) {
  return (
    <div className="line-toggles">
      {GROUPS.map(({ group, label }) => {
        const inGroup = subjects.filter((subject) => subject.group === group)
        return inGroup.length > 0 && <Group key={group} label={label} subjects={inGroup} slots={slots} onToggle={onToggle} />
      })}
    </div>
  )
}
