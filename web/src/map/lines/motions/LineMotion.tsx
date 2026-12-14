import type { ComponentType } from 'react'
import type { Motion } from '../style/lineStyle'
import { Comets } from './Comets'
import { Dots } from './Dots'
import type { MotionProps } from './motion'
import { Packets } from './Packets'
import { Pulse } from './Pulse'
import { Tube } from './Tube'

/** A new style is a file in this folder and a line here. */
const MOTION_PARTS: Record<Motion, ComponentType<MotionProps> | null> = {
  dots: Dots,
  comets: Comets,
  packets: Packets,
  tube: Tube,
  pulse: Pulse,
  none: null,
}

export function LineMotion({ motion, ...props }: MotionProps & { motion: Motion }) {
  const Part = MOTION_PARTS[motion]
  return Part && <g className="map-motion"><Part {...props} /></g>
}
