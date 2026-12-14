import type { Rates } from '../../../shared/formatFigures'
import { level } from '../lineStrength'
import { DIRECTION_COLORS, type LineStyle } from '../style/lineStyle'
import type { Stream } from './motion'

interface Line {
  rates: Rates
  /** The colour of a VLAN or trunk line, which both directions keep. */
  color: string | null
  reference: number
}

/** What travels over a line: download and upload, each at its own pace. */
export function lineStreams({ rates, color, reference }: Line, style: LineStyle): Stream[] {
  const stream = (bitsPerSecond: number, chosen: string, isBack: boolean) =>
    ({ color: color ?? chosen, bitsPerSecond, level: level(bitsPerSecond, reference), isBack })
  const down = stream(rates.download, style.colorTo ?? DIRECTION_COLORS.to, false)
  const up = stream(rates.upload, style.colorBack ?? DIRECTION_COLORS.back, true)
  return [down, up].filter((one) => one.bitsPerSecond > 0)
}
