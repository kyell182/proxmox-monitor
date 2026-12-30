// The map itself: boxes and lines on a surface to drag and zoom.

import { Background, MiniMap, ReactFlow, ReactFlowProvider } from '@xyflow/react'
import { useState } from 'react'
import type { Site } from '../sites/site'
import { BridgeNode } from './boxes/BridgeNode'
import { GroupNode } from './boxes/GroupNode'
import { GuestNode } from './boxes/GuestNode'
import { HostNode } from './boxes/HostNode'
import { minimapColor } from './boxes/minimapColor'
import type { MapView } from './build/mapView'
import { InfoCard } from './card/InfoCard'
import { MotionBoard } from './lines/canvas/MotionBoard'
import { Motions } from './lines/canvas/MotionContext'
import { MotionLayer } from './lines/canvas/MotionLayer'
import { useBoxCard } from './card/useBoxCard'
import { applyFocus } from './focus/applyFocus'
import { findMatches } from './focus/findMatches'
import { findPath } from './focus/findPath'
import { FlowEdge } from './lines/FlowEdge'
import { referenceRate } from './lines/lineStrength'
import { TrafficReference } from './lines/TrafficReference'
import { TrafficEdge } from './lines/TrafficEdge'
import { useMapLayout, type LayoutOptions } from './useMapLayout'
import { FIT_OPTIONS } from './view/fitOptions'
import { FitOnResize } from './view/FitOnResize'
import { FollowRegion } from './view/FollowRegion'
import { MapLegend } from './view/MapLegend'
import { MapToolbar } from './view/MapToolbar'
import { MapZoom } from './view/MapZoom'
import { toRegion, type MapRegion } from './view/region'
import { usePaneSize } from './view/usePaneSize'

const NODE_TYPES = { host: HostNode, bridge: BridgeNode, guest: GuestNode, guestGroup: GroupNode }
const EDGE_TYPES = { traffic: TrafficEdge, flow: FlowEdge }
// A small map is overseen at a glance, and the overview would only cover boxes.
const MINIMAP_FROM_BOXES = 12

interface Props extends LayoutOptions {
  site: Site
  view: MapView
  onViewChange: (wanted: Partial<MapView>) => void
  /** The part zoomed in on; without one the whole map is shown. */
  region?: MapRegion | null
  onRegion?: (region: MapRegion | null) => void
}

/** The map itself. What was searched for, or else the box under the mouse, stays bright. */
export function MapCanvas(props: Props) {
  // The provider lets the drawing below ask for its own size.
  return <ReactFlowProvider><Drawing {...props} /></ReactFlowProvider>
}

function Drawing({ site, view, onViewChange, region, onRegion, ...placing }: Props) {
  const pane = usePaneSize()
  const layout = useMapLayout(site, view, placing)
  const card = useBoxCard()
  const [board] = useState(() => new MotionBoard())
  const [query, setQuery] = useState('')
  const matches = findMatches(layout.nodes, query)
  // A search wins: zooming to a find can slide another box under a resting mouse.
  const wanted = matches.length > 0 ? matches : card.openId ? [card.openId] : []
  const shown = applyFocus(layout, wanted.length > 0 ? findPath(layout, wanted) : null)
  const reference = referenceRate(site.guests.flatMap((guest) => [guest.downloadBitsPerSecond, guest.uploadBitsPerSecond]))

  return (
    <TrafficReference.Provider value={reference}>
    <Motions.Provider value={board}>
        <ReactFlow
          nodes={shown.nodes}
          edges={shown.edges}
          nodeTypes={NODE_TYPES}
          edgeTypes={EDGE_TYPES}
          onNodesChange={layout.onNodesChange}
          onNodeDragStop={layout.remember}
          onNodeMouseEnter={(_, node) => card.enter(node.id)}
          onNodeMouseLeave={card.leave}
          onNodeClick={(_, node) => card.pin(node.id)}
          onPaneClick={card.close}
          fitView={!region}
          // Only a move by hand is remembered, not the fitting the map does itself.
          onMoveEnd={(event, viewport) => event && onRegion?.(toRegion(viewport, pane))}
          fitViewOptions={FIT_OPTIONS}
          minZoom={0.2}
          nodesConnectable={false}
          deleteKeyCode={null}
        >
          <Background />
        <MotionLayer />
          <MapZoom onRegion={onRegion} />
          {layout.nodes.length > MINIMAP_FROM_BOXES && <MiniMap pannable zoomable nodeColor={minimapColor} style={{ width: 160, height: 100 }} />}
          <MapLegend />
          <MapToolbar view={view} onViewChange={onViewChange} query={query} matches={matches} onQueryChange={setQuery} />
          {region ? <FollowRegion region={region} /> : <FitOnResize />}
          <InfoCard site={site} card={card} />
        </ReactFlow>
    </Motions.Provider>
    </TrafficReference.Provider>
  )
}
