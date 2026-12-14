import { useEffect } from 'react'
import { useTurn } from '../pages/useRotation'
import type { Turning } from '../pages/ScreenPages'
import type { ScreenData } from '../screen'
import { overlaps } from './arrange'
import { Tile } from './Tile'
import './grid.css'

/** How long a page stays when the screen does not say. */
const PAGE_SECONDS = 20
const LIST_SECONDS = 10

/** A layout arranged by hand: blocks placed on the canvas, with pages that take turns. */
export function GridPages({ data: { screen, sites }, turning }: { data: ScreenData; turning?: Turning }) {
  const pages = screen.pages ?? []
  const turn = useTurn(turning ? 0 : screen.rotateSeconds || (pages.length > 1 ? PAGE_SECONDS : LIST_SECONDS))
  const current = (turning ? turning.page : turn) % Math.max(1, pages.length)
  const round = turning ? 0 : Math.floor(turn / Math.max(1, pages.length))
  const onPages = turning?.onPages
  useEffect(() => onPages?.(pages.length), [onPages, pages.length])

  return (
    <div className="screen-grid">
      {pages.length > 1 && <span className="screen__turn muted">{current + 1} van {pages.length}</span>}
      {pages[current]?.blocks.map((block, index, blocks) => (
        <Tile key={`${current}-${block.id}`} block={block} sites={sites} round={round} isOnTop={blocks.slice(0, index).some((under) => overlaps(block, under))} />
      ))}
    </div>
  )
}
