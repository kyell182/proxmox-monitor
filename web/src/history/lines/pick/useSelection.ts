import { useState } from 'react'
import { DEFAULT_SLOTS, keepKnown, parseSlots, toggleSlot, type Slots } from './selection'

interface Selection {
  slots: Slots
  toggle: (id: string) => void
}

/** What was switched on, remembered in this browser per location and tab. A screen shows the total only. */
export function useSelection(key: string, known: string[], isFixed: boolean): Selection {
  const [changed, setChanged] = useState<Record<string, Slots>>({})
  const storageKey = `history-lines:${key}`
  const saved = changed[storageKey] ?? parseSlots(localStorage.getItem(storageKey))
  const slots = isFixed ? DEFAULT_SLOTS : keepKnown(saved, known)

  function toggle(id: string) {
    const next = toggleSlot(slots, id)
    localStorage.setItem(storageKey, JSON.stringify(next))
    setChanged((previous) => ({ ...previous, [storageKey]: next }))
  }

  return { slots, toggle }
}
