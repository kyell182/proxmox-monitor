/** How the lines of the map move. The same names are in server/screens/line_style.py. */
export type Motion = 'dots' | 'comets' | 'packets' | 'tube' | 'pulse' | 'none'

export interface LineStyle {
  motion: Motion
  /** The box lights up softly when something arrives. */
  arrival: boolean
  /** Towards a machine and back from it; null keeps the colours of the style. VLAN lines keep theirs. */
  colorTo: string | null
  colorBack: string | null
}

export const DEFAULT_LINE_STYLE: LineStyle = { motion: 'dots', arrival: false, colorTo: null, colorBack: null }

export const MOTIONS: [Motion, string][] = [
  ['dots', 'Stippen'],
  ['comets', 'Kometen'],
  ['packets', 'Datapakketjes'],
  ['tube', 'Lichtbuis'],
  ['pulse', 'Puls'],
  ['none', 'Geen beweging'],
]

/** The colours of the two directions when nothing was chosen. */
export const DIRECTION_COLORS = { to: '#38bdf8', back: '#f59e0b' }
