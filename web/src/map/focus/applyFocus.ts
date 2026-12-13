import type { MapGraph } from '../mapTypes'
import type { Focus } from './findPath'

/** Fades everything outside the focus and marks the lines inside it. Without a focus the map is left as it is. */
export function applyFocus(graph: MapGraph, focus: Focus | null): MapGraph {
  if (!focus) return graph
  return {
    nodes: graph.nodes.map((node) => (focus.nodes.has(node.id) ? node : { ...node, className: 'map-faded' })),
    edges: graph.edges.map((edge) => {
      if (!edge.data) return edge
      const mark = focus.edges.has(edge.id) ? { isPointed: true } : { isFaded: true }
      return { ...edge, data: { ...edge.data, ...mark } }
    }),
  }
}
