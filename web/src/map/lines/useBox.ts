import { useInternalNode } from '@xyflow/react'
import type { Box } from './shortestEnds'

/** Where a box of the map is and how large, once it is measured. */
export function useBox(id: string): Box | null {
  const node = useInternalNode(id)
  const { width, height } = node?.measured ?? {}
  if (!node || !width || !height) return null
  return { ...node.internals.positionAbsolute, width, height }
}
