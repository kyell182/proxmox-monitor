// One switch for a line, and the groups they come in.

import { lineClass, seriesStyle } from '../../chart/chartLine'
import type { Subject } from '../subjects'
import type { Slots } from './selection'

export const GROUPS: { group: Subject['group']; label: string }[] = [
  { group: 'total', label: 'Alles samen' },
  { group: 'extra', label: 'Ook tonen' },
  { group: 'node', label: 'Servers' },
  { group: 'guest', label: "VM's en containers" },
  { group: 'storage', label: 'Opslag' },
]

export const byName = (first: Subject, second: Subject) => first.label.localeCompare(second.label)

/** A switch for one line, in the colour of that line while it is on. */
export function Toggle({ subject, slots, onToggle }: { subject: Subject; slots: Slots; onToggle: (id: string) => void }) {
  const slot = slots.indexOf(subject.id)
  const isOn = slot >= 0
  return (
    <button
      type="button"
      className={`small line-toggle ${isOn ? lineClass('line-toggle--on', { slot, isDashed: false }) : ''}`}
      style={isOn ? seriesStyle(slot) : undefined}
      aria-pressed={isOn}
      onClick={() => onToggle(subject.id)}
    >
      {subject.label}
    </button>
  )
}
