import type { VlanBadge } from './build/vlans'
import type { Edge, Node } from '@xyflow/react'
import type { Severity } from '../attention/attention'
import type { Rates } from '../shared/formatFigures'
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
  /** Only for a guest in a group, which has no line of its own to show it on. */
  traffic: Rates | null
  /** All its VLANs, for a guest on more than one. */
  vlans: VlanBadge[]
  problem: BoxProblem | null
}

export interface GroupData extends Record<string, unknown> {
  title: string
  color: string
  guestCount: number
  traffic: Rates
}

export interface TrafficData extends Record<string, unknown> {
  /** Null when the figure cannot be told for this line, for instance the second card of a guest. */
  bitsPerSecond: number | null
  /** The same split in two, for the label. */
  rates?: Rates | null
  vlan: number | null
  isActive: boolean
  /** A card that carries several VLANs. */
  isTrunk?: boolean
  /** Outside what the person is looking at. */
  isFaded?: boolean
  /** Part of what the person is looking at, so it may tell more. */
  isPointed?: boolean
}

export type MapNode = Node<HostData | BridgeData | GuestData | GroupData>
export type MapEdge = Edge<TrafficData>

export interface MapGraph {
  nodes: MapNode[]
  edges: MapEdge[]
}
