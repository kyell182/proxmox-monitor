import { useNodesState } from '@xyflow/react'
import { useCallback, useEffect, useMemo } from 'react'
import type { Site } from '../sites/site'
import { buildMap } from './build/buildMap'
import type { MapView } from './build/mapView'
import type { MapNode } from './mapTypes'
import { layoutKey, loadPositions, savePositions, type Positions } from './storedPositions'

function placeNodes(fresh: MapNode[], current: MapNode[], remembered: Positions): MapNode[] {
  return fresh.map((node) => {
    const known = current.find((entry) => entry.id === node.id)
    // A guest in a group has a fixed place inside it.
    const position = node.parentId ? node.position : (known?.position ?? remembered[node.id] ?? node.position)
    // The measured size is kept, so the info card knows how large a box is after fresh figures.
    return { ...node, measured: known?.measured, position }
  })
}

interface LayoutOptions {
  only?: string[]
  isFixed?: boolean
}

/** The boxes and lines of a site, where the person left them. */
export function useMapLayout(site: Site, view: MapView, { only, isFixed = false }: LayoutOptions = {}) {
  const graph = useMemo(() => buildMap(site, view, only), [site, view, only])
  const key = layoutKey(site.id, view.groupBy)
  const remembered = useCallback(() => (isFixed ? {} : loadPositions(key)), [isFixed, key])
  const [nodes, setNodes, onNodesChange] = useNodesState<MapNode>(placeNodes(graph.nodes, [], remembered()))

  useEffect(() => {
    setNodes((current) => placeNodes(graph.nodes, current, remembered()))
  }, [graph, remembered, setNodes])

  const remember = useCallback(() => {
    const moved = Object.fromEntries(nodes.filter((node) => !node.parentId).map((node) => [node.id, node.position]))
    // Merged, so hidden guests keep the place they were given.
    savePositions(key, { ...loadPositions(key), ...moved })
  }, [nodes, key])
  return { nodes, edges: graph.edges, onNodesChange, remember }
}
