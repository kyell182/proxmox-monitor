import type { ClusterNode, Site } from '../../sites/site'
import type { Problems } from '../boxes/boxProblems'
import type { HostData, MapEdge, MapNode } from '../mapTypes'
import { COLUMN_X, bridgeId, findBridge, hostId } from './mapIds'
import { ROW_GAP, average, spread } from './spread'

/** Each bridge at the height of what hangs on it. */
export function bridgeNodes(site: Site, targetHeights: Map<string, number>, lines: MapEdge[]): MapNode[] {
  const wanted = site.bridges.map((bridge, index) => {
    const heights = lines.filter((edge) => edge.source === bridgeId(bridge)).map((edge) => targetHeights.get(edge.target) ?? 0)
    return { id: bridgeId(bridge), wantedY: average(heights, index * ROW_GAP) }
  })
  const placed = spread(wanted)
  return site.bridges.map((bridge) => ({
    id: bridgeId(bridge),
    type: 'bridge',
    position: { x: COLUMN_X.bridge, y: placed.get(bridgeId(bridge)) ?? 0 },
    data: {
      name: bridge.name,
      address: bridge.address,
      ports: bridge.ports,
      // Counted over all guests, also the ones the person chose to hide.
      guestCount: site.guests.filter((guest) => guest.nics.some((nic) => findBridge(site, guest, nic) === bridge)).length,
    },
  }))
}

function hostData(site: Site, node: ClusterNode, problems: Problems): HostData {
  const guests = site.guests.filter((guest) => guest.node === node.name)
  return {
    name: node.name,
    isOnline: node.isOnline,
    cpu: node.cpu,
    memory: node.memory,
    runningGuests: guests.filter((guest) => guest.status === 'running').length,
    totalGuests: guests.length,
    problem: problems.node(node.name),
  }
}

export function hostNodes(site: Site, bridges: MapNode[], problems: Problems): MapNode[] {
  const wanted = site.nodes.map((node, index) => {
    const own = site.bridges.filter((bridge) => bridge.node === node.name).map((bridge) => bridges.find((entry) => entry.id === bridgeId(bridge))?.position.y ?? 0)
    return { id: hostId(node.name), wantedY: average(own, index * ROW_GAP) }
  })
  const placed = spread(wanted)
  return site.nodes.map((node) => ({
    id: hostId(node.name),
    type: 'host',
    position: { x: COLUMN_X.host, y: placed.get(hostId(node.name)) ?? 0 },
    data: hostData(site, node, problems),
  }))
}
