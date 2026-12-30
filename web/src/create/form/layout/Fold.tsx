// A part of the form that opens on a click.

import type { ReactNode } from 'react'

interface Props {
  title: string
  /** What is chosen in it, so that it need not be opened to see that. */
  chosen: string
  children: ReactNode
}

/** A part of the form that most people leave as it is. */
export function Fold({ title, chosen, children }: Props) {
  return (
    // The browser cannot point at a wrong field that is folded away, so the part opens itself first.
    <details className="create__fold" onInvalidCapture={(event) => { event.currentTarget.open = true }}>
      <summary>{title}{chosen && <span className="muted">{chosen}</span>}</summary>
      <div className="create__fold-body">{children}</div>
    </details>
  )
}
