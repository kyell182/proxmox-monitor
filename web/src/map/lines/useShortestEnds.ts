import { shortestEnds, type LineEnds } from './shortestEnds'
import { useBox } from './useBox'

/** The ends of a line by where its two boxes are now; until they are measured, the ends the library gives. */
export function useShortestEnds(source: string, target: string, given: LineEnds): LineEnds {
  const from = useBox(source)
  const to = useBox(target)
  return from && to ? shortestEnds(from, to) : given
}
