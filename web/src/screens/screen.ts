import type { Timeframe } from '../history/history'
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
