import { useEffect } from 'react'
import type { Site } from '../../sites/site'
import { useTurn } from '../pages/useRotation'
import type { Turning } from '../pages/ScreenPages'
import type { Block, ScreenData } from '../screen'
import { BlockContent } from './BlockContent'
import { GRID, needsSite } from './blocks'
import './grid.css'

/** How long a page stays when the screen does not say. */
const PAGE_SECONDS = 20
const LIST_SECONDS = 10

function Tile({ block, sites, zoom, round }: { block: Block; sites: Site[]; zoom: number; round: number }) {
  const own = block.siteId ? sites.filter((site) => site.id === block.siteId) : needsSite(block.kind) ? sites.slice(0, 1) : sites
  const place = { gridColumn: `${block.x + 1} / span ${block.w}`, gridRow: `${block.y + 1} / span ${block.h}` }
  // The map draws its lines wrongly inside an enlarged box; it fits itself to the block anyway.
  const scale = block.kind === 'map' ? 1 : (zoom * block.scale) / 100
  const isNamed = needsSite(block.kind) && own.length > 0 && sites.length > 1
  return (
    <section className={`screen-tile screen-tile--${block.kind}`} style={place}>
      <div className="screen-tile__body" style={{ zoom: scale }}>
        {isNamed && <h3 className="screen-tile__site">{own[0].name}</h3>}
        <div className="screen-tile__content">
          <BlockContent block={block} sites={own} round={round} />
        </div>
      </div>
    </section>
  )
}

/** A layout arranged by hand: a grid as large as the screen, with pages that take turns. */
export function GridPages({ data: { screen, sites }, turning }: { data: ScreenData; turning?: Turning }) {
  const pages = screen.pages ?? []
  const turn = useTurn(turning ? 0 : screen.rotateSeconds || (pages.length > 1 ? PAGE_SECONDS : LIST_SECONDS))
  const current = (turning ? turning.page : turn) % Math.max(1, pages.length)
  const round = turning ? 0 : Math.floor(turn / Math.max(1, pages.length))
  const onPages = turning?.onPages
  useEffect(() => onPages?.(pages.length), [onPages, pages.length])

  return (
    <div className="screen-grid" style={{ gap: GRID.gap, padding: GRID.padding }}>
      {pages.length > 1 && <span className="screen__turn muted">{current + 1} van {pages.length}</span>}
      {pages[current]?.blocks.map((block) => (
        <Tile key={`${current}-${block.id}`} block={block} sites={sites} zoom={screen.zoomPercent / 100} round={round} />
      ))}
    </div>
  )
}
