import type { Guest, Site } from '../../sites/site'
import { findProblems, type Problems } from '../boxes/boxProblems'
import type { MapEdge, MapGraph, MapNode } from '../mapTypes'
import { flowEdges } from './flowEdges'
import { groupNodes, middleOfGroup } from './groupNodes'
import { groupGuests } from './groups'
import { looseGuests } from './guestNodes'
import { PLAIN_VIEW, type GroupBy, type MapView } from './mapView'
import { bridgeNodes, hostNodes } from './serverNodes'
import { groupEdges, guestEdges, uplinkEdges } from './trafficEdges'

/** The right-hand side of the map: the guests, loose or in groups, and the lines to them. */
interface GuestColumn {
  nodes: MapNode[]
  lines: MapEdge[]
  heights: Map<string, number>
}

function orderedGuests(site: Site): Guest[] {
  return [...site.guests].sort((a, b) => a.node.localeCompare(b.node) || a.name.localeCompare(b.name))
}

function guestColumn(site: Site, guests: Guest[], groupBy: GroupBy, problems: Problems): GuestColumn {
  if (groupBy === 'none') {
    const nodes = looseGuests(guests, problems)
    const heights = new Map(nodes.map((node) => [node.id, node.position.y]))
    return { nodes, lines: guests.flatMap((guest) => guestEdges(site, guest)), heights }
  }
  const groups = groupGuests(site, guests, groupBy)
  const nodes = groupNodes(groups, problems)
  const heights = new Map(nodes.filter((node) => node.type === 'guestGroup').map((node) => [node.id, middleOfGroup(node)]))
  return { nodes, lines: groupEdges(groups), heights }
}

/**
 * Turns a site into the boxes (servers, bridges, guests) and lines of the map. With `only`, just
 * those guests are drawn; the servers and bridges still count all of them.
 */
export function buildMap(site: Site, view: MapView = PLAIN_VIEW, only?: string[]): MapGraph {
  const problems = findProblems(site)
  // A guest with a problem stays on the map, or hiding the guests that are off would hide the problem.
  const guests = orderedGuests(site)
    .filter((guest) => !only || only.includes(guest.id))
    .filter((guest) => !view.hideStopped || guest.status === 'running' || problems.guest(guest.id))
  const column = guestColumn(site, guests, view.groupBy, problems)
  const bridges = bridgeNodes(site, column.heights, column.lines)
  return {
    nodes: [...hostNodes(site, bridges, problems), ...bridges, ...column.nodes],
    edges: [...uplinkEdges(site, column.lines), ...column.lines, ...flowEdges(site.flows, guests)],
  }
}
