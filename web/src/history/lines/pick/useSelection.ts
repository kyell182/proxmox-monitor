// Which lines are switched on.

import { useState } from 'react'
import { DEFAULT_SLOTS, keepKnown, parseSlots, setSlots, toggleSlot, type Slots } from './selection'

interface Selection {
  slots: Slots
  toggle: (id: string) => void
  setMany: (ids: string[], isOn: boolean) => void
}

/** What was switched on, remembered in this browser per location and tab. A screen shows the total only. */
export function useSelection(key: string, known: string[], isFixed: boolean): Selection {
  const [changed, setChanged] = useState<Record<string, Slots>>({})
  const storageKey = `history-lines-2:${key}`
  const saved = changed[storageKey] ?? parseSlots(localStorage.getItem(storageKey))
  const slots = isFixed ? DEFAULT_SLOTS : keepKnown(saved, known)

  function change(next: Slots) {
    localStorage.setItem(storageKey, JSON.stringify(next))
    setChanged((previous) => ({ ...previous, [storageKey]: next }))
  }

  return { slots, toggle: (id) => change(toggleSlot(slots, id)), setMany: (ids, isOn) => change(setSlots(slots, ids, isOn)) }
}
