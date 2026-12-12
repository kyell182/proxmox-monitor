import { TOTAL } from './subjects'

/** More lines than this can no longer be told apart. */
export const SLOT_COUNT = 6

/** Per colour the chosen subject, so a line keeps its colour while others come and go. */
export type Slots = (string | null)[]

export const DEFAULT_SLOTS: Slots = [TOTAL, null, null, null, null, null]

export function toggleSlot(slots: Slots, id: string): Slots {
  if (slots.includes(id)) return slots.map((chosen) => (chosen === id ? null : chosen))
  const free = slots.indexOf(null)
  return free < 0 ? slots : slots.map((chosen, index) => (index === free ? id : chosen))
}

/** A removed guest must not keep its colour occupied. */
export function keepKnown(slots: Slots, known: string[]): Slots {
  return slots.map((id) => (id && known.includes(id) ? id : null))
}

export function parseSlots(text: string | null): Slots {
  try {
    const saved: unknown = JSON.parse(text ?? 'null')
    if (!Array.isArray(saved)) return DEFAULT_SLOTS
    return DEFAULT_SLOTS.map((_, index) => (typeof saved[index] === 'string' ? saved[index] : null))
  } catch {
    // A damaged entry in the browser only loses the choice of lines.
    return DEFAULT_SLOTS
  }
}
