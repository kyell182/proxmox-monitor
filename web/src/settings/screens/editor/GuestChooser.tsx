import { useState } from 'react'
import type { Guest } from '../../../sites/site'
import { CheckList } from '../../CheckList'

/** Above this many machines a search field helps. */
const SEARCH_FROM = 8

interface GuestChooserProps {
  guests: Guest[]
  guestIds: string[]
  guestTags: string[]
  /** What the block shows while nothing is picked. */
  emptyText?: string
  onChange: (changes: { guestIds?: string[]; guestTags?: string[] }) => void
}

/** Which machines a table, map or chart shows: picked one by one, or by tag. */
export function GuestChooser({ guests, guestIds, guestTags, emptyText = 'Alle machines. Vink aan om alleen die te tonen.', onChange }: GuestChooserProps) {
  const [search, setSearch] = useState('')
  const tags = [...new Set([...guests.flatMap((guest) => guest.tags), ...guestTags])].sort()
  const found = guests.filter((guest) => guest.name.toLowerCase().includes(search.toLowerCase()))
  const picked = guestIds.length + guestTags.length

  return (
    <div className="guest-chooser">
      <p className="muted">
        {picked === 0 ? emptyText : 'Alleen wat aangevinkt is, of een aangevinkte tag heeft.'}
        {picked > 0 && <button type="button" className="quiet small" onClick={() => onChange({ guestIds: [], guestTags: [] })}>Alles tonen</button>}
      </p>
      {tags.length > 0 && <CheckList legend="Met tag" options={tags.map((tag) => ({ key: tag, label: tag }))} chosen={guestTags} onChange={(chosen) => onChange({ guestTags: chosen })} />}
      {guests.length > SEARCH_FROM && <input aria-label="Zoek een machine" placeholder="Zoek een machine" value={search} onChange={(event) => setSearch(event.target.value)} />}
      <div className="guest-chooser__list">
        <CheckList legend="Deze machines" options={found.map((guest) => ({ key: guest.id, label: guest.name }))} chosen={guestIds} onChange={(chosen) => onChange({ guestIds: chosen })} />
      </div>
    </div>
  )
}
