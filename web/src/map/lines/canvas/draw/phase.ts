import { dotSeconds } from '../../lineStrength'
import type { Stream } from '../../motions/motion'

const wrap = (share: number) => share - Math.floor(share)

/** How far along its line each of `count` things is, from the start of the line. */
export function shares(stream: Stream, count: number, seconds: number): number[] {
  return Array.from({ length: count }, (_, index) => {
    const share = wrap(seconds / dotSeconds(stream.level) + index / count)
    return stream.isBack ? 1 - share : share
  })
}
