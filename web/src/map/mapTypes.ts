import type { Edge, Node } from '@xyflow/react'
import type { GuestKind, GuestStatus } from '../sites/site'

export interface HostData extends Record<string, unknown> {
  name: string
  isOnline: boolean
  cpu: number
  memory: number
}

export interface BridgeData extends Record<string, unknown> {
  name: string
  address: string | null
  ports: string[]
}

export interface GuestData extends Record<string, unknown> {
  name: string
  kind: GuestKind
  status: GuestStatus
  alwaysOn: boolean
}

export interface TrafficData extends Record<string, unknown> {
  /** Null when the figure cannot be told for this line, for instance the second card of a guest. */
  bitsPerSecond: number | null
  vlan: number | null
  isActive: boolean
}

export type MapNode = Node<HostData | BridgeData | GuestData>
export type MapEdge = Edge<TrafficData>

export interface MapGraph {
  nodes: MapNode[]
  edges: MapEdge[]
}
