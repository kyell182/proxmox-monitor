// The pages of an own layout.

interface PageTabsProps {
  count: number
  current: number
  onChoose: (page: number) => void
  onAdd: () => void
  onRemove: () => void
}

const MOST_PAGES = 10

export function PageTabs({ count, current, onChoose, onAdd, onRemove }: PageTabsProps) {
  return (
    <div className="actions">
      {Array.from({ length: count }, (_, page) => (
        <button key={page} type="button" className={`small ${page === current ? 'outline-accent' : ''}`} aria-pressed={page === current} onClick={() => onChoose(page)}>
          Pagina {page + 1}
        </button>
      ))}
      {count < MOST_PAGES && <button type="button" className="quiet small" onClick={onAdd}>+ Pagina</button>}
      {count > 1 && <button type="button" className="quiet small" onClick={onRemove}>Pagina verwijderen</button>}
    </div>
  )
}
