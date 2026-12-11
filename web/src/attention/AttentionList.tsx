import type { AttentionItem } from './attention'
import { describeAttention } from './describeAttention'

interface AttentionListProps {
  items: AttentionItem[]
  /** Shows the site name per line; off when the list is already inside one site. */
  showSite?: boolean
  onOpenSite?: (siteId: string) => void
}

function AttentionRow({ item, showSite, onOpenSite }: { item: AttentionItem } & Omit<AttentionListProps, 'items'>) {
  const { title, advice } = describeAttention(item)
  const canOpen = showSite && onOpenSite
  return (
    <li className={`attention-row attention-row--${item.severity}`}>
      <div>
        <strong>{title}</strong>
        {showSite && <span className="muted"> · {item.siteName}</span>}
        <p className="muted">{advice}</p>
      </div>
      {canOpen && <button className="small" onClick={() => onOpenSite(item.siteId)}>Bekijk</button>}
    </li>
  )
}

export function AttentionList({ items, showSite = true, onOpenSite }: AttentionListProps) {
  if (items.length === 0) return null
  return (
    <section className="card" aria-labelledby="attention-title">
      <h2 id="attention-title">Aandacht nodig</h2>
      <ul className="attention-list">
        {items.map((item) => (
          <AttentionRow key={`${item.siteId}-${item.subjectName}-${item.reason}`} item={item} showSite={showSite} onOpenSite={onOpenSite} />
        ))}
      </ul>
    </section>
  )
}
