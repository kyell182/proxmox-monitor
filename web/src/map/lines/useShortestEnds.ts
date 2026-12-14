import { useInternalNode, type InternalNode } from '@xyflow/react'
import { shortestEnds, type Box, type LineEnds } from './shortestEnds'

function boxOf(node: InternalNode | undefined): Box | null {
  const { width, height } = node?.measured ?? {}
  if (!node || !width || !height) return null
  return { ...node.internals.positionAbsolute, width, height }
}

/** The ends of a line by where its two boxes are now; until they are measured, the ends the library gives. */
export function useShortestEnds(source: string, target: string, given: LineEnds): LineEnds {
  const from = boxOf(useInternalNode(source))
  const to = boxOf(useInternalNode(target))
  return from && to ? shortestEnds(from, to) : given
}
