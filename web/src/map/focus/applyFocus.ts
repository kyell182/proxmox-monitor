import type { MapGraph } from '../mapTypes'
import type { Focus } from './findPath'

/** Fades everything outside the focus. Without a focus the map is left as it is. */
export function applyFocus(graph: MapGraph, focus: Focus | null): MapGraph {
  if (!focus) return graph
  return {
    nodes: graph.nodes.map((node) => (focus.nodes.has(node.id) ? node : { ...node, className: 'map-faded' })),
    edges: graph.edges.map((edge) => {
      if (!edge.data || focus.edges.has(edge.id)) return edge
      return { ...edge, data: { ...edge.data, isFaded: true } }
    }),
  }
}
