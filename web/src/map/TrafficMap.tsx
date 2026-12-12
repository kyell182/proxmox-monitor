import { Background, Controls, MiniMap, ReactFlow, useNodesState } from '@xyflow/react'
import '@xyflow/react/dist/style.css'
import { useCallback, useEffect, useMemo } from 'react'
import type { Site } from '../sites/site'
import { BridgeNode } from './BridgeNode'
import { FlowEdge } from './FlowEdge'
import { GuestNode } from './GuestNode'
import { HostNode } from './HostNode'
import { TrafficEdge } from './TrafficEdge'
import { buildMap } from './buildMap'
import type { MapNode } from './mapTypes'
import { forgetPositions, loadPositions, savePositions, type Positions } from './storedPositions'
import './map.css'

const NODE_TYPES = { host: HostNode, bridge: BridgeNode, guest: GuestNode }
// A small map is overseen at a glance, and the overview would only cover boxes.
const MINIMAP_FROM_BOXES = 12
const EDGE_TYPES = { traffic: TrafficEdge, flow: FlowEdge }

function placeNodes(fresh: MapNode[], current: MapNode[], remembered: Positions): MapNode[] {
  return fresh.map((node) => ({ ...node, position: current.find((entry) => entry.id === node.id)?.position ?? remembered[node.id] ?? node.position }))
}

function toPositions(nodes: MapNode[]): Positions {
  return Object.fromEntries(nodes.map((node) => [node.id, node.position]))
}

export function TrafficMap({ site }: { site: Site }) {
  const graph = useMemo(() => buildMap(site), [site])
  const [nodes, setNodes, onNodesChange] = useNodesState<MapNode>(placeNodes(graph.nodes, [], loadPositions(site.id)))

  useEffect(() => {
    setNodes((current) => placeNodes(graph.nodes, current, loadPositions(site.id)))
  }, [graph, site.id, setNodes])

  const remember = useCallback(() => savePositions(site.id, toPositions(nodes)), [nodes, site.id])
  const resetLayout = () => {
    forgetPositions(site.id)
    setNodes(graph.nodes)
  }

  return (
    <section className="card traffic-map" aria-label="Kaart van het netwerk">
      <div className="card__head">
        <h2>Kaart</h2>
        <button className="quiet small" onClick={resetLayout}>Indeling herstellen</button>
      </div>
      <div className="traffic-map__canvas">
        <ReactFlow
          nodes={nodes}
          edges={graph.edges}
          nodeTypes={NODE_TYPES}
          edgeTypes={EDGE_TYPES}
          onNodesChange={onNodesChange}
          onNodeDragStop={remember}
          fitView
          minZoom={0.2}
          nodesConnectable={false}
          deleteKeyCode={null}
        >
          <Background />
          <Controls showInteractive={false} />
          {nodes.length > MINIMAP_FROM_BOXES && <MiniMap pannable zoomable style={{ width: 140, height: 90 }} />}
        </ReactFlow>
      </div>
      <p className="muted small">
        Het verkeer op een grijze of VLAN-lijn is het totaal van die VM of container. Paarse bogen tonen wie met wie praat; die zijn er alleen als de
        teller op de Proxmox-server draait.
      </p>
    </section>
  )
}
