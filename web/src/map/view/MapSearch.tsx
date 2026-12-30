// The search field of the map.

import { useReactFlow } from '@xyflow/react'
import type { FormEvent } from 'react'

interface Props {
  query: string
  matches: string[]
  onChange: (query: string) => void
}

/** Typing fades the rest; Enter brings what was found into view. */
export function MapSearch({ query, matches, onChange }: Props) {
  const { fitView } = useReactFlow()
  const show = (event: FormEvent) => {
    event.preventDefault()
    if (matches.length > 0) void fitView({ nodes: matches.map((id) => ({ id })), maxZoom: 1.2, padding: '25%', duration: 400 })
  }
  return (
    <form role="search" onSubmit={show}>
      <input type="search" aria-label="Zoek op de kaart" placeholder="Zoek naam, tag of adres" value={query} onChange={(event) => onChange(event.target.value)} />
      {query.trim() && matches.length === 0 && <span className="muted">Niets gevonden</span>}
    </form>
  )
}
