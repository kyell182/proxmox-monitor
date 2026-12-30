// Finds the largest scale at which something still fits.

import type { Size } from '../canvas'

const SMALLEST = 0.25
const LARGEST = 3
/** Halving this often comes within a percent of the best size. */
const STEPS = 8

/** The largest scale up to `most` at which the content fits; `fits` tries one. */
export function largestFit(fits: (scale: number) => boolean, most = LARGEST): number {
  if (fits(most)) return most
  let [low, high] = [SMALLEST, most]
  for (let step = 0; step < STEPS; step++) {
    const middle = (low + high) / 2
    if (fits(middle)) low = middle
    else high = middle
  }
  return low
}

/** For content that stretches: how much larger or smaller than the size it was drawn for. */
export function designScale(room: Size, design: Size): number {
  return Math.min(LARGEST, Math.max(SMALLEST, Math.min(room.width / design.width, room.height / design.height)))
}

const isWider = (node: Element) => node.scrollWidth > node.clientWidth + 1

/** Whether something inside is cut off sideways, such as a table that scrolls in its own box. */
export function isCutOffSideways(content: Element): boolean {
  return [content, ...content.querySelectorAll('*')].some(
    (node) => !(node instanceof SVGElement) && isWider(node) && getComputedStyle(node).overflowX !== 'visible',
  )
}
