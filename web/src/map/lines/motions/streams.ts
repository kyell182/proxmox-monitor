import type { Rates } from '../../../shared/formatFigures'
import { DIRECTION_COLORS, type LineStyle } from '../style/lineStyle'
import type { Stream } from './motion'

/** Styles that show the two directions apart. */
const TWO_WAY = new Set(['comets', 'packets', 'pulse'])

interface Line {
  rates: Rates | null
  bitsPerSecond: number
  color: string
  /** A VLAN or trunk line, which keeps its own colour. */
  isColored: boolean
}

/** What travels over a line in the chosen style. */
export function lineStreams(line: Line, style: LineStyle): Stream[] {
  const pick = (chosen: string | null, fallback: string) => (line.isColored ? line.color : (chosen ?? fallback))
  const isTwoWay = TWO_WAY.has(style.motion) && line.rates !== null
  const fallback = style.motion === 'dots' ? line.color : DIRECTION_COLORS.to
  const to = { color: pick(style.colorTo, fallback), bitsPerSecond: isTwoWay ? line.rates!.download : line.bitsPerSecond, isBack: false }
  if (!isTwoWay) return [to]
  const back = { color: pick(style.colorBack, DIRECTION_COLORS.back), bitsPerSecond: line.rates!.upload, isBack: true }
  return [to, back].filter((stream) => stream.bitsPerSecond > 0)
}
