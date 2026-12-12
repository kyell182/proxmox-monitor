import { Background, Controls, MiniMap, ReactFlow, useNodesState } from '@xyflow/react'
import '@xyflow/react/dist/style.css'
import { useCallback, useEffect, useMemo, useRef } from 'react'
import type { Site } from '../sites/site'
import { BridgeNode } from './boxes/BridgeNode'
import { GuestNode } from './boxes/GuestNode'
import { HostNode } from './boxes/HostNode'
import { buildMap } from './buildMap'
import { InfoCard } from './card/InfoCard'
import { useBoxCard } from './card/useBoxCard'
import { FlowEdge } from './lines/FlowEdge'
import { TrafficEdge } from './lines/TrafficEdge'
import type { MapNode } from './mapTypes'
import { forgetPositions, loadPositions, savePositions, type Positions } from './storedPositions'
import { FIT_OPTIONS } from './view/fitOptions'
import { FitOnResize } from './view/FitOnResize'
import { MapLegend } from './view/MapLegend'
import { useFullscreen } from './view/useFullscreen'
import './map.css'
import './boxes/nodes.css'

const NODE_TYPES = { host: HostNode, bridge: BridgeNode, guest: GuestNode }
// A small map is overseen at a glance, and the overview would only cover boxes.
const MINIMAP_FROM_BOXES = 12
const EDGE_TYPES = { traffic: TrafficEdge, flow: FlowEdge }

function placeNodes(fresh: MapNode[], current: MapNode[], remembered: Positions): MapNode[] {
  return fresh.map((node) => {
    const known = current.find((entry) => entry.id === node.id)
    // The measured size is kept, so the info card knows how large a box is after fresh figures.
    return { ...node, measured: known?.measured, position: known?.position ?? remembered[node.id] ?? node.position }
  })
}

function toPositions(nodes: MapNode[]): Positions {
  return Object.fromEntries(nodes.map((node) => [node.id, node.position]))
}

/** The boxes and lines of a site, where the person left them. */
function useMapLayout(site: Site) {
  const graph = useMemo(() => buildMap(site), [site])
  const [nodes, setNodes, onNodesChange] = useNodesState<MapNode>(placeNodes(graph.nodes, [], loadPositions(site.id)))

  useEffect(() => {
    setNodes((current) => placeNodes(graph.nodes, current, loadPositions(site.id)))
  }, [graph, site.id, setNodes])

  const remember = useCallback(() => savePositions(site.id, toPositions(nodes)), [nodes, site.id])
  const reset = () => {
    forgetPositions(site.id)
    // Without the old positions every box falls back to the place the map gives it.
    setNodes((current) => placeNodes(graph.nodes, current, {}).map((node, index) => ({ ...node, position: graph.nodes[index].position })))
  }
  return { nodes, edges: graph.edges, onNodesChange, remember, reset }
}

function MapCanvas({ site, layout }: { site: Site; layout: ReturnType<typeof useMapLayout> }) {
  const card = useBoxCard()
  return (
    <ReactFlow
      nodes={layout.nodes}
      edges={layout.edges}
      nodeTypes={NODE_TYPES}
      edgeTypes={EDGE_TYPES}
      onNodesChange={layout.onNodesChange}
      onNodeDragStop={layout.remember}
      onNodeMouseEnter={(_, node) => card.enter(node.id)}
      onNodeMouseLeave={card.leave}
      onNodeClick={(_, node) => card.pin(node.id)}
      onPaneClick={card.close}
      fitView
      fitViewOptions={FIT_OPTIONS}
      minZoom={0.2}
      nodesConnectable={false}
      deleteKeyCode={null}
    >
      <Background />
      <Controls showInteractive={false} />
      {layout.nodes.length > MINIMAP_FROM_BOXES && <MiniMap pannable zoomable style={{ width: 140, height: 90 }} />}
      <MapLegend />
      <FitOnResize />
      <InfoCard site={site} card={card} />
    </ReactFlow>
  )
}

export function TrafficMap({ site }: { site: Site }) {
  const frame = useRef<HTMLElement>(null)
  const { isFullscreen, toggle } = useFullscreen(frame)
  const layout = useMapLayout(site)

  return (
    <section ref={frame} className={`card traffic-map ${isFullscreen ? 'traffic-map--full' : ''}`} aria-label="Kaart van het netwerk">
      <div className="card__head">
        <h2>Kaart</h2>
        <div className="actions">
          <button className="quiet small" onClick={layout.reset}>Indeling herstellen</button>
          <button className="small" aria-pressed={isFullscreen} onClick={toggle}>{isFullscreen ? 'Sluit volledig scherm' : 'Volledig scherm'}</button>
        </div>
      </div>
      <div className="traffic-map__canvas">
        <MapCanvas site={site} layout={layout} />
      </div>
    </section>
  )
}
