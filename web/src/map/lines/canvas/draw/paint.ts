import type { LineStyle, Motion } from '../../style/lineStyle'
import { BITS_PER_MEGABIT } from '../../style/lineStyle'
import type { MovingTrack } from '../MotionBoard'
import { comets } from './comets'
import { dots } from './dots'
import { packets } from './packets'
import type { Brush, Painter } from './painter'
import { pulse } from './pulse'
import { rings } from './rings'
import { tube } from './tube'

/** A new style is a file in this folder and a line here. */
const PAINTERS: Record<Motion, Painter | null> = { dots, comets, packets, tube, pulse, none: null }

const FADED = 0.18

export function paint(brush: Omit<Brush, 'opacity'>, track: MovingTrack, style: LineStyle): void {
  const own = { ...brush, opacity: track.isFaded ? FADED : 1 }
  own.context.globalAlpha = own.opacity
  PAINTERS[style.motion]?.(own, track)
  if (style.arrival && track.into) rings(own, track.into, track.streams, style.steadyMbps * BITS_PER_MEGABIT)
}
