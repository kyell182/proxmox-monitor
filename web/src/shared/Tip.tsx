// An explanation that floats up when something is pointed at.

import { useId, type ReactNode } from 'react'
import './infoTip.css'

interface TipProps {
  text: ReactNode
  children: ReactNode
  /** False around something that can be focused itself, which then shows the text. */
  isFocusable?: boolean
}

/** Explains what it wraps on pointing, tabbing or tapping. Use it instead of a `title`. */
export function Tip({ text, children, isFocusable = true }: TipProps) {
  const id = useId()
  return (
    <span className="info-tip info-tip--wrap info-tip-area" tabIndex={isFocusable ? 0 : undefined} aria-describedby={id}>
      {children}
      <span className="info-tip__panel" role="tooltip" id={id}>{text}</span>
    </span>
  )
}
