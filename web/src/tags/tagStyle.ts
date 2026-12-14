import type { CSSProperties } from 'react'
import './tags.css'

/** Hands the colour of a tag to `.tag-badge`; without one the badge stays as it is. */
export function tagStyle(color?: string): CSSProperties | undefined {
  return color ? ({ '--tag-color': color } as CSSProperties) : undefined
}
