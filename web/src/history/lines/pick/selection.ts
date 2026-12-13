import { TOTAL } from '../subjects'

/** Per colour the chosen subject, so a line keeps its colour while others come and go. */
export type Slots = (string | null)[]

export const DEFAULT_SLOTS: Slots = [TOTAL]

export function toggleSlot(slots: Slots, id: string): Slots {
  if (slots.includes(id)) return slots.map((chosen) => (chosen === id ? null : chosen))
  const free = slots.indexOf(null)
  return free < 0 ? [...slots, id] : slots.map((chosen, index) => (index === free ? id : chosen))
}

/** Switches all of these on or off; what already is that way keeps its colour. */
export function setSlots(slots: Slots, ids: string[], isOn: boolean): Slots {
  return ids.filter((id) => slots.includes(id) !== isOn).reduce(toggleSlot, slots)
}

/** A removed guest must not keep its colour occupied. */
export function keepKnown(slots: Slots, known: string[]): Slots {
  return slots.map((id) => (id && known.includes(id) ? id : null))
}

export function parseSlots(text: string | null): Slots {
  try {
    const saved: unknown = JSON.parse(text ?? 'null')
    if (!Array.isArray(saved)) return DEFAULT_SLOTS
    return saved.map((id) => (typeof id === 'string' ? id : null))
  } catch {
    // A damaged entry in the browser only loses the choice of lines.
    return DEFAULT_SLOTS
  }
}
