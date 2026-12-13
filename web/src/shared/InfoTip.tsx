import { useId, type ReactNode } from 'react'
import './infoTip.css'

/** A question mark that explains on pointing, tabbing or tapping. */
export function InfoTip({ label, children }: { label?: string; children: ReactNode }) {
  const id = useId()
  return (
    <span className="info-tip" tabIndex={0} aria-describedby={id}>
      <span className="info-tip__mark" aria-hidden="true">?</span>
      {label && <span className="info-tip__label">{label}</span>}
      <span className="info-tip__panel" role="tooltip" id={id}>{children}</span>
    </span>
  )
}
