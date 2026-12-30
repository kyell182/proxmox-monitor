// Where on a line the moving things are.

import type { MovingStream } from '../../motions/motion'

const wrap = (share: number) => share - Math.floor(share)

/** How far along its line each of `count` things is, from the start of the line. */
export function shares(stream: MovingStream, count: number): number[] {
  return Array.from({ length: count }, (_, index) => {
    const share = wrap(stream.trips + index / count)
    return stream.isBack ? 1 - share : share
  })
}
