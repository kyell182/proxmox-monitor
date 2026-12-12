import type { Bridge, ClusterNode, Guest, Nic, Site } from '../sites/site'
import { findProblems, type Problems } from './boxes/boxProblems'
import type { HostData, MapEdge, MapGraph, MapNode } from './mapTypes'
import { ROW_GAP, average, spread } from './spread'

export const COLUMN_X = { host: 0, bridge: 340, guest: 700 }

const hostId = (node: string) => `node:${node}`
const bridgeId = (bridge: Bridge) => `bridge:${bridge.id}`
const guestId = (guest: Guest) => `guest:${guest.id}`

function totalTraffic(guest: Guest): number {
  return guest.downloadBitsPerSecond + guest.uploadBitsPerSecond
}

function findBridge(site: Site, guest: Guest, nic: Nic): Bridge | undefined {
  return site.bridges.find((bridge) => bridge.node === guest.node && bridge.name === nic.bridge)
}

function orderedGuests(site: Site): Guest[] {
  return [...site.guests].sort((a, b) => a.node.localeCompare(b.node) || a.name.localeCompare(b.name))
}

function guestEdges(site: Site, guest: Guest): MapEdge[] {
  return guest.nics.flatMap((nic, index) => {
    const bridge = findBridge(site, guest, nic)
    if (!bridge) return []
    const bitsPerSecond = index === 0 ? totalTraffic(guest) : null
    const isActive = guest.status === 'running' && (bitsPerSecond ?? 0) > 0
    return [{
      id: `${guestId(guest)}>${bridgeId(bridge)}#${index}`,
      source: bridgeId(bridge),
      target: guestId(guest),
      type: 'traffic',
      data: { bitsPerSecond, vlan: nic.vlan, isActive },
    }]
  })
}

function uplinkEdges(site: Site, guestLines: MapEdge[]): MapEdge[] {
  return site.bridges.map((bridge) => {
    const load = guestLines.filter((edge) => edge.source === bridgeId(bridge)).reduce((sum, edge) => sum + (edge.data?.bitsPerSecond ?? 0), 0)
    return {
      id: `${hostId(bridge.node)}>${bridgeId(bridge)}`,
      source: hostId(bridge.node),
      target: bridgeId(bridge),
      type: 'traffic',
      data: { bitsPerSecond: load, vlan: null, isActive: load > 0 },
    }
  })
}

/** One line per pair of guests, whichever way the traffic goes. */
function flowEdges(site: Site): MapEdge[] {
  const known = new Set(site.guests.map((guest) => guest.id))
  const pairs = new Map<string, { ends: [string, string]; bitsPerSecond: number }>()
  for (const flow of site.flows.filter((entry) => known.has(entry.source) && known.has(entry.target))) {
    const ends = [flow.source, flow.target].sort() as [string, string]
    const total = (pairs.get(ends.join('~'))?.bitsPerSecond ?? 0) + flow.bitsPerSecond
    pairs.set(ends.join('~'), { ends, bitsPerSecond: total })
  }
  return [...pairs].map(([key, { ends, bitsPerSecond }]) => ({
    id: `flow:${key}`,
    source: `guest:${ends[0]}`,
    target: `guest:${ends[1]}`,
    sourceHandle: 'flow-out',
    targetHandle: 'flow-in',
    type: 'flow',
    data: { bitsPerSecond, vlan: null, isActive: bitsPerSecond > 0 },
  }))
}

function guestNodes(guests: Guest[], problems: Problems): MapNode[] {
  return guests.map((guest, row) => ({
    id: guestId(guest),
    type: 'guest',
    position: { x: COLUMN_X.guest, y: row * ROW_GAP },
    data: {
      name: guest.name,
      kind: guest.kind,
      status: guest.status,
      alwaysOn: guest.alwaysOn,
      cpu: guest.cpu,
      memory: guest.memory,
      ip: guest.nics.find((nic) => nic.ip)?.ip ?? null,
      tags: guest.tags,
      problem: problems.guest(guest.id),
    },
  }))
}

function bridgeNodes(site: Site, guestRows: Map<string, number>, lines: MapEdge[]): MapNode[] {
  const wanted = site.bridges.map((bridge, index) => {
    const rows = lines.filter((edge) => edge.source === bridgeId(bridge)).map((edge) => guestRows.get(edge.target) ?? 0)
    return { id: bridgeId(bridge), wantedY: average(rows, index * ROW_GAP) }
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
      guestCount: new Set(lines.filter((edge) => edge.source === bridgeId(bridge)).map((edge) => edge.target)).size,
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

function hostNodes(site: Site, bridges: MapNode[], problems: Problems): MapNode[] {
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

/** Turns a site into the boxes (servers, bridges, guests) and lines of the map. */
export function buildMap(site: Site): MapGraph {
  const problems = findProblems(site)
  const guests = guestNodes(orderedGuests(site), problems)
  const guestRows = new Map(guests.map((node) => [node.id, node.position.y]))
  const lines = orderedGuests(site).flatMap((guest) => guestEdges(site, guest))
  const bridges = bridgeNodes(site, guestRows, lines)
  return {
    nodes: [...hostNodes(site, bridges, problems), ...bridges, ...guests],
    edges: [...uplinkEdges(site, lines), ...lines, ...flowEdges(site)],
  }
}
