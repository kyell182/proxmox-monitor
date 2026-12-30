// One graph together or one per machine.

import { useState } from 'react'

export type Layout = 'together' | 'separate'

export const LAYOUTS: { value: Layout; label: string }[] = [
  { value: 'together', label: 'Samen' },
  { value: 'separate', label: 'Apart' },
]

const STORAGE_KEY = 'history-layout'

/** One chart or a chart each, remembered in this browser. A screen always shows the one chart. */
export function useLayout(isFixed: boolean): [Layout, (layout: Layout) => void] {
  const [layout, setLayout] = useState<Layout>(() => (localStorage.getItem(STORAGE_KEY) === 'separate' ? 'separate' : 'together'))

  function choose(next: Layout) {
    localStorage.setItem(STORAGE_KEY, next)
    setLayout(next)
  }

  return [isFixed ? 'together' : layout, choose]
}
