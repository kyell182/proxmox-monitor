import type { Guest, Site } from '../../sites/site'
import { PANELS, type Block, type BlockKind, type ScreenSettings } from '../screen'

/** The same numbers draw the screen and the editor on top of its preview. */
export const GRID = { columns: 12, rows: 8, gap: 12, padding: 16 }

export const BLOCK_KINDS: { key: BlockKind; label: string }[] = [...PANELS, { key: 'text', label: 'Titel of tekst' }, { key: 'clock', label: 'Klok' }]

export const labelOf = (kind: BlockKind) => BLOCK_KINDS.find((entry) => entry.key === kind)!.label

/** Blocks about one location; the others can show all of them. */
export const needsSite = (kind: BlockKind) => !['attention', 'locations', 'text', 'clock'].includes(kind)

export const choosesGuests = (kind: BlockKind) => kind === 'guests' || kind === 'map'

export function chosenGuests(site: Site, { guestIds, guestTags }: Pick<Block, 'guestIds' | 'guestTags'>): Guest[] {
  if (guestIds.length === 0 && guestTags.length === 0) return site.guests
  return site.guests.filter((guest) => guestIds.includes(guest.id) || guest.tags.some((tag) => guestTags.includes(tag)))
}

/** The locations a screen shows, as the server decides for its link. */
export function visibleSites(screen: ScreenSettings, sites: Site[]): Site[] {
  if (!screen.pages?.length) return sites.filter((site) => screen.siteIds.length === 0 || screen.siteIds.includes(site.id))
  const shown = screen.pages.flatMap((page) => page.blocks).filter((block) => block.kind !== 'text' && block.kind !== 'clock')
  return sites.filter((site) => shown.some((block) => block.siteId === '' || block.siteId === site.id))
}
