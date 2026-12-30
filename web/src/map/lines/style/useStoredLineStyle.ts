// Remembers the line style in this browser.

import { useState } from 'react'
import { DEFAULT_LINE_STYLE, type LineStyle } from './lineStyle'

const KEY = 'proxmox-monitor:line-style'

function stored(): LineStyle {
  try {
    return { ...DEFAULT_LINE_STYLE, ...(JSON.parse(localStorage.getItem(KEY) ?? '{}') as Partial<LineStyle>) }
  } catch {
    return DEFAULT_LINE_STYLE
  }
}

function keep(style: LineStyle): void {
  try {
    localStorage.setItem(KEY, JSON.stringify(style))
  } catch {
    // Full or blocked storage only costs the remembered choice.
  }
}

/** The style this person chose, remembered in this browser. */
export function useStoredLineStyle() {
  const [style, setStyle] = useState(stored)
  const change = (wanted: Partial<LineStyle>) => {
    const next = { ...style, ...wanted }
    keep(next)
    setStyle(next)
  }
  return { style, change }
}
