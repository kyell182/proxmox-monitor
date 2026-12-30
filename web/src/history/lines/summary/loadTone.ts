// Whether a figure is high enough to colour.

import { meterTone, type MeterTone } from '../../../guests/meterTone'
import type { Metric } from '../../metrics'

const WORDS: Record<MeterTone, string> = { ok: '', busy: 'hoog', full: 'zeer hoog' }

/** Whether a figure deserves attention, in the same way as the bars in the tables. Colour never says it alone. */
export function loadTone(metric: Metric, fraction: number): { className: string; word: string } {
  const tone = metric.isLoad ? meterTone(fraction) : 'ok'
  return { className: `tone--${tone}`, word: WORDS[tone] }
}
