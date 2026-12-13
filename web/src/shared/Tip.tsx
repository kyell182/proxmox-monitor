import { useId, type ReactNode } from 'react'
import './infoTip.css'

/** Explains what it wraps on pointing, tabbing or tapping. Use it instead of a `title`. */
export function Tip({ text, children }: { text: ReactNode; children: ReactNode }) {
  const id = useId()
  return (
    <span className="info-tip info-tip--wrap info-tip-area" tabIndex={0} aria-describedby={id}>
      {children}
      <span className="info-tip__panel" role="tooltip" id={id}>{text}</span>
    </span>
  )
}
