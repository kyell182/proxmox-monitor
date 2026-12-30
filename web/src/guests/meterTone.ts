// Which colour a fill level gets.

import { FULL_WARNING_FRACTION } from '../attention/limits'

const BUSY_FRACTION = 0.75

export type MeterTone = 'ok' | 'busy' | 'full'

export function meterTone(fraction: number): MeterTone {
  if (fraction >= FULL_WARNING_FRACTION) return 'full'
  return fraction >= BUSY_FRACTION ? 'busy' : 'ok'
}
