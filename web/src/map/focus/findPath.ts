// Which boxes and lines belong to the one pointed at, so the rest can fade.

import type { MapGraph, MapNode } from '../mapTypes'

export interface Focus {
  nodes: Set<string>
  edges: Set<string>
}

type Direction = 'up' | 'down'

function children(graph: MapGraph, id: string): MapNode[] {
  return graph.nodes.filter((node) => node.parentId === id)
}

/** Follows the lines from a box towards its server, or away from it towards the guests. */
function walk(graph: MapGraph, id: string, direction: Direction, focus: Focus): void {
  focus.nodes.add(id)
  if (direction === 'down') children(graph, id).forEach((child) => focus.nodes.add(child.id))
  const lines = graph.edges.filter((edge) => edge.type === 'traffic' && (direction === 'up' ? edge.target : edge.source) === id)
  for (const edge of lines) {
    focus.edges.add(edge.id)
    walk(graph, direction === 'up' ? edge.source : edge.target, direction, focus)
  }
}

function addTalkers(graph: MapGraph, id: string, focus: Focus): void {
  const flows = graph.edges.filter((edge) => edge.type === 'flow' && (edge.source === id || edge.target === id))
  for (const flow of flows) {
    focus.edges.add(flow.id)
    focus.nodes.add(flow.source)
    focus.nodes.add(flow.target)
  }
}

/** Everything that belongs to these boxes: the way to their server, what hangs under them and who they talk to. */
export function findPath(graph: MapGraph, ids: string[]): Focus {
  const focus: Focus = { nodes: new Set(), edges: new Set() }
  for (const id of ids) {
    const parent = graph.nodes.find((node) => node.id === id)?.parentId
    if (parent) {
      focus.nodes.add(id)
      walk(graph, parent, 'up', focus)
    } else {
      walk(graph, id, 'up', focus)
      walk(graph, id, 'down', focus)
    }
    addTalkers(graph, id, focus)
  }
  return focus
}
