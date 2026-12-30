// Places the info card next to its box.

import { useLayoutEffect, useRef, useState } from 'react'
import type { Site } from '../../sites/site'
import { GuestCard } from './GuestCard'
import { HostCard } from './HostCard'
import { placeCard } from './placeCard'
import type { BoxCard } from './useBoxCard'
import { useScreenBox } from './useScreenBox'
import './card.css'

const CARD_WIDTH = 280

/** Servers and guests have a card; a bridge already shows all there is to it. */
function content(site: Site, id: string) {
  const guest = site.guests.find((entry) => `guest:${entry.id}` === id)
  if (guest) return <GuestCard site={site} guest={guest} />
  const node = site.nodes.find((entry) => `node:${entry.name}` === id)
  return node ? <HostCard site={site} node={node} /> : null
}

function OpenCard({ site, id, card }: { site: Site; id: string; card: BoxCard }) {
  const element = useRef<HTMLDivElement>(null)
  const [sizes, setSizes] = useState({ height: 0, canvas: { width: 0, height: 0 } })
  const box = useScreenBox(id)
  const { openId, isPinned } = card
  useLayoutEffect(() => {
    const own = element.current
    const map = own?.offsetParent
    if (own && map) setSizes({ height: own.offsetHeight, canvas: { width: map.clientWidth, height: map.clientHeight } })
  }, [openId, isPinned, site, box !== null])
  const body = content(site, id)
  if (!box || !body) return null
  const position = placeCard(box, { width: CARD_WIDTH, height: sizes.height }, sizes.canvas)
  return (
    <div ref={element} className="map-card nodrag nopan nowheel" style={{ ...position, width: CARD_WIDTH }} onMouseEnter={card.stay} onMouseLeave={card.leave}>
      {body}
      {card.isPinned ? (
        <button className="quiet small" onClick={card.close}>Sluiten</button>
      ) : (
        <p className="muted small">Klik op het blok om dit kaartje vast te zetten.</p>
      )}
    </div>
  )
}

export function InfoCard({ site, card }: { site: Site; card: BoxCard }) {
  return card.openId ? <OpenCard site={site} id={card.openId} card={card} /> : null
}
