import { useInternalNode, useViewport } from '@xyflow/react'
import type { MapNode } from '../mapTypes'
import type { Box } from './placeCard'

/** Where a box is on the screen; it follows panning, zooming and dragging. */
export function useScreenBox(id: string): Box | null {
  // The internal node knows its place on the map, also for a guest inside a group.
  const node = useInternalNode<MapNode>(id)
  const { x, y, zoom } = useViewport()
  if (!node) return null
  const width = (node.measured?.width ?? 0) * zoom
  const height = (node.measured?.height ?? 0) * zoom
  const place = node.internals.positionAbsolute
  return { x: place.x * zoom + x, y: place.y * zoom + y, width, height }
}
