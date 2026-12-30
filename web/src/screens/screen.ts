// What a screen is: its parts, settings and choices.

import type { Timeframe } from '../history/history'
import type { MetricKey } from '../history/metrics'
import type { LineStyle } from '../map/lines/style/lineStyle'
import type { Positions } from '../map/storedPositions'
import type { MapRegion } from '../map/view/region'
import type { CanvasKey } from './grid/canvas'
import type { Palette } from '../shell/palettes'
import type { Site } from '../sites/site'

export type PanelKey = 'attention' | 'locations' | 'servers' | 'storage' | 'guests' | 'history' | 'map' | 'disks' | 'backups'

export const PANELS: { key: PanelKey; label: string }[] = [
  { key: 'attention', label: 'Aandachtspunten' },
  { key: 'locations', label: 'Locaties' },
  { key: 'servers', label: 'Servers' },
  { key: 'storage', label: 'Opslag' },
  { key: 'guests', label: "VM's en containers" },
  { key: 'history', label: 'Grafieken' },
  { key: 'map', label: 'Kaart' },
  { key: 'disks', label: 'Schijven en pools' },
  { key: 'backups', label: 'Back-ups' },
]

export type BlockKind = PanelKey | 'text' | 'clock'

/** One frame of a layout arranged by hand, on a fine grid of 96 by 48 over the canvas. */
export interface Block {
  id: string
  kind: BlockKind
  x: number
  y: number
  w: number
  h: number
  /** Empty means every location, for the blocks that can show more than one. */
  siteId: string
  /** The machines of a table or map: those picked or carrying one of the tags; both empty means all. */
  guestIds: string[]
  guestTags: string[]
  metric: MetricKey
  period: Timeframe
  /** Text size in percent; 0 follows the size of the block. */
  scale: number
  text: string
  /** The part of the map that was zoomed in on; missing shows all of it. */
  region?: MapRegion | null
  /** The boxes of a map that were moved by hand; missing leaves them where the map puts them. */
  positions?: Positions | null
}

export interface ScreenPage {
  /** How fine the grid is that the blocks are placed on. */
  columns: number
  /** Later blocks lie on top of earlier ones. */
  blocks: Block[]
}

/** How long a page of a screen may stay, and how long it does when nothing was chosen. */
export const TURN_SECONDS = { least: 5, most: 600 }
export const DEFAULT_SECONDS = 20

export interface ScreenSettings {
  name: string
  panels: PanelKey[]
  /** Empty means every location. */
  siteIds: string[]
  /** 0 shows everything at once. */
  rotateSeconds: number
  zoomPercent: number
  theme: 'dark' | 'light'
  palette: Palette
  /** How far back the graphs go; nobody can choose that on the screen itself. */
  historyPeriod?: Timeframe
  /** Arranged by hand; missing or empty means the panels are laid out by themselves. */
  pages?: ScreenPage[]
  /** The screen an arranged layout is made for. */
  canvas?: CanvasKey
  /** "2 van 3" in a corner and under a long list; missing means shown. */
  showPageNumber?: boolean
  /** Kept free around the picture, for a tv that cuts off its edges. */
  marginPercent?: number
  /** How the lines of its maps move; missing means dots. */
  lineStyle?: LineStyle
}

export interface Screen extends ScreenSettings {
  id: string
  /** False for a link made before the server kept it readable. */
  canCopyLink?: boolean
}

export interface ScreenData {
  screen: Screen
  sites: Site[]
}

const HASH_KEY = '#scherm='

/** The key of a screen sits after the #, which a browser never sends to a server or a log. */
export function screenTokenFrom(hash: string): string | null {
  return hash.startsWith(HASH_KEY) ? hash.slice(HASH_KEY.length) : null
}

export function screenLink(origin: string, token: string): string {
  return `${origin}/${HASH_KEY}${token}`
}
