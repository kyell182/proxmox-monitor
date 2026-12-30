// The list of problems, as the server found them.

import { useState } from 'react'
import type { AttentionItem } from './attention'

interface AttentionListProps {
  items: AttentionItem[]
  /** Shows the site name per line; off when the list is already inside one site. */
  showSite?: boolean
  onOpenSite?: (siteId: string) => void
  /** So many show at first, the rest after a click. A screen on the wall has no one to click, so there all show. */
  shownAtFirst?: number
}

function AttentionRow({ item, showSite, onOpenSite }: { item: AttentionItem } & Pick<AttentionListProps, 'showSite' | 'onOpenSite'>) {
  const canOpen = showSite && onOpenSite
  return (
    <li className={`attention-row attention-row--${item.severity}`}>
      <div>
        <strong>{item.title}</strong>
        {showSite && <span className="muted"> · {item.siteName}</span>}
        <p className="muted">{item.advice}</p>
      </div>
      {canOpen && <button className="small" onClick={() => onOpenSite(item.siteId)}>Bekijk</button>}
    </li>
  )
}

export function AttentionList({ items, showSite = true, onOpenSite, shownAtFirst }: AttentionListProps) {
  const [isAll, setIsAll] = useState(false)
  if (items.length === 0) return null
  // One more line costs no more than the button that would hide it.
  const canFold = shownAtFirst !== undefined && items.length > shownAtFirst + 1
  const shown = canFold && !isAll ? items.slice(0, shownAtFirst) : items
  return (
    <section className="card" aria-labelledby="attention-title">
      <h2 id="attention-title">Aandacht nodig{canFold && ` (${items.length})`}</h2>
      <ul className="attention-list">
        {shown.map((item) => (
          <AttentionRow key={`${item.siteId}-${item.subjectId}-${item.reason}`} item={item} showSite={showSite} onOpenSite={onOpenSite} />
        ))}
      </ul>
      {canFold && (
        <button type="button" className="small quiet" aria-expanded={isAll} onClick={() => setIsAll(!isAll)}>
          {isAll ? 'Minder tonen' : `Nog ${items.length - shown.length} tonen`}
        </button>
      )}
    </section>
  )
}
