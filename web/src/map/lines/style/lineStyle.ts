/** How the lines of the map move. The same names are in server/screens/line_style.py. */
export type Motion = 'dots' | 'comets' | 'packets' | 'tube' | 'pulse' | 'none'

export interface LineStyle {
  motion: Motion
  /** Boxes ping as traffic arrives and leaves. */
  arrival: boolean
  /** From this many Mbps a ring stays lit instead of pinging; 0 never does. */
  steadyMbps: number
  /** Towards a machine and back from it; null keeps the colours of the style. VLAN lines keep theirs. */
  colorTo: string | null
  colorBack: string | null
}

export const DEFAULT_LINE_STYLE: LineStyle = { motion: 'dots', arrival: false, steadyMbps: 100, colorTo: null, colorBack: null }

export const MOTIONS: [Motion, string][] = [
  ['dots', 'Stippen'],
  ['comets', 'Kometen'],
  ['packets', 'Datapakketjes'],
  ['tube', 'Lichtbuis'],
  ['pulse', 'Puls'],
  ['none', 'Geen beweging'],
]

export const BITS_PER_MEGABIT = 1_000_000

export const STEADY_CHOICES: [number, string][] = [
  [1, '1 Mbps'],
  [10, '10 Mbps'],
  [100, '100 Mbps'],
  [1_000, '1 Gbps'],
  [10_000, '10 Gbps'],
  [0, 'Nooit'],
]

/** Download and upload, when nothing was chosen. */
export const DIRECTION_COLORS = { to: '#38bdf8', back: '#f59e0b' }
