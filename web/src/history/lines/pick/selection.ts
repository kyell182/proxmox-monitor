import { EXTRA, TOTAL } from '../subjects'

/** Per colour the chosen subject, so a line keeps its colour while others come and go. */
export type Slots = (string | null)[]

export const DEFAULT_SLOTS: Slots = [TOTAL]

/** The total and the figure next to it always have the same colour; the rest starts after them. */
const OWN_SLOT: Record<string, number> = { [TOTAL]: 0, [EXTRA]: 1 }
const FIRST_FREE_SLOT = 2

export function toggleSlot(slots: Slots, id: string): Slots {
  if (slots.includes(id)) return slots.map((chosen) => (chosen === id ? null : chosen))
  const next = Array.from({ length: Math.max(slots.length, FIRST_FREE_SLOT) }, (_, index) => slots[index] ?? null)
  const free = next.indexOf(null, FIRST_FREE_SLOT)
  next[OWN_SLOT[id] ?? (free < 0 ? next.length : free)] = id
  return next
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
