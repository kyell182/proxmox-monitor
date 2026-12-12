import { useNodes, useViewport } from '@xyflow/react'
import type { MapNode } from '../mapTypes'
import type { Box } from './placeCard'

/** Where a box is on the screen; it follows panning, zooming and dragging. */
export function useScreenBox(id: string): Box | null {
  const node = useNodes<MapNode>().find((entry) => entry.id === id)
  const { x, y, zoom } = useViewport()
  if (!node) return null
  const width = (node.measured?.width ?? 0) * zoom
  const height = (node.measured?.height ?? 0) * zoom
  return { x: node.position.x * zoom + x, y: node.position.y * zoom + y, width, height }
}
