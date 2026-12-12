import type { Edge, Node } from '@xyflow/react'
import type { Severity } from '../attention/attention'
import type { GuestKind, GuestStatus } from '../sites/site'

/** What is wrong with one box, to make it stand out. */
export interface BoxProblem {
  severity: Severity
  notes: { title: string; advice: string }[]
}

export interface HostData extends Record<string, unknown> {
  name: string
  isOnline: boolean
  cpu: number
  memory: number
  runningGuests: number
  totalGuests: number
  problem: BoxProblem | null
}

export interface BridgeData extends Record<string, unknown> {
  name: string
  address: string | null
  ports: string[]
  guestCount: number
}

export interface GuestData extends Record<string, unknown> {
  name: string
  kind: GuestKind
  status: GuestStatus
  alwaysOn: boolean
  cpu: number
  memory: number
  ip: string | null
  tags: string[]
  problem: BoxProblem | null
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
