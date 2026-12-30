// Makes blocks and places them on the pages of a screen.

import type { Block, BlockKind, ScreenPage, ScreenSettings } from '../screen'
import { GRID, needsSite } from './blocks'

const MOST_PAGES = 10
/** Sizes tried for a new block, the preferred one first. */
const SIZES = [{ w: 48, h: 24 }, { w: 32, h: 18 }, { w: 24, h: 12 }, { w: 16, h: 8 }]
const FILLS_A_PAGE: BlockKind[] = ['guests', 'map']

let made = 0
const newId = () => `b${Date.now().toString(36)}${(made++).toString(36)}`

export function newBlock(kind: BlockKind, place: Pick<Block, 'x' | 'y' | 'w' | 'h'>, siteId = ''): Block {
  return { id: newId(), kind, ...place, siteId, guestIds: [], guestTags: [], metric: 'cpu', period: 'day', scale: 0, text: kind === 'text' ? 'Titel' : '' }
}

export const emptyPage = (): ScreenPage => ({ columns: GRID.columns, blocks: [] })

export const overlaps = (a: Pick<Block, 'x' | 'y' | 'w' | 'h'>, b: Block) => a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h

/** Where a new block fits on a page, or null when the page is full. */
export function freeSpot(blocks: Block[]) {
  for (const { w, h } of SIZES) {
    for (let y = 0; y + h <= GRID.rows; y++) {
      for (let x = 0; x + w <= GRID.columns; x++) {
        if (!blocks.some((block) => overlaps({ x, y, w, h }, block))) return { x, y, w, h }
      }
    }
  }
  return null
}

function wanted(screen: ScreenSettings, sites: { id: string }[]): { kind: BlockKind; siteId: string }[] {
  const shown = sites.filter((site) => screen.siteIds.length === 0 || screen.siteIds.includes(site.id))
  return screen.panels.flatMap((kind) => (needsSite(kind) ? shown.map((site) => ({ kind: kind as BlockKind, siteId: site.id })) : [{ kind: kind as BlockKind, siteId: '' }]))
}

/** A starting point for arranging by hand, with what the screen shows now: four to a page, big things alone. */
export function arrange(screen: ScreenSettings, sites: { id: string }[]): ScreenPage[] {
  const pages: ScreenPage[] = [emptyPage()]
  for (const { kind, siteId } of wanted(screen, sites)) {
    const isBig = FILLS_A_PAGE.includes(kind)
    let page = pages[pages.length - 1]
    const isFull = isBig ? page.blocks.length > 0 : freeSpot(page.blocks)?.w !== SIZES[0].w
    if (isFull) pages.push((page = emptyPage()))
    const place = isBig ? { x: 0, y: 0, w: GRID.columns, h: GRID.rows } : freeSpot(page.blocks)!
    page.blocks.push({ ...newBlock(kind, place, siteId), period: screen.historyPeriod ?? 'day' })
  }
  return pages.slice(0, MOST_PAGES)
}
