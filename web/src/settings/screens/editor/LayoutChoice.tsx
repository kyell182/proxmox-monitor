// Automatic or own layout.

import { useState } from 'react'
import { arrange } from '../../../screens/grid/arrange'
import type { ScreenPage, ScreenSettings } from '../../../screens/screen'

interface LayoutChoiceProps {
  fields: ScreenSettings
  locations: { id: string }[]
  onChange: (changes: Partial<ScreenSettings>) => void
}

/** Laid out by the monitor, or arranged by hand starting from what that showed. */
export function LayoutChoice({ fields, locations, onChange }: LayoutChoiceProps) {
  const [kept, setKept] = useState<ScreenPage[]>([])
  const choose = (value: string) => {
    if (value === 'arranged') return onChange({ pages: kept.length ? kept : arrange(fields, locations) })
    // Kept, so switching back and forth loses nothing until saving.
    setKept(fields.pages ?? [])
    onChange({ pages: [] })
  }
  return (
    <label>
      Indeling
      <select value={fields.pages?.length ? 'arranged' : 'automatic'} onChange={(event) => choose(event.target.value)}>
        <option value="automatic">Automatisch</option>
        <option value="arranged">Zelf indelen</option>
      </select>
    </label>
  )
}
