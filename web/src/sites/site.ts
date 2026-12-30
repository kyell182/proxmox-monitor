// What a location looks like. The server sends the same shape.

import type { AttentionItem } from '../attention/attention'
import type { Hardware } from '../hardware/hardware'

export type GuestKind = 'vm' | 'container'
export type GuestStatus = 'running' | 'stopped'

/** One network card of a guest: the bridge it is plugged into and, if any, its VLAN tag. */
export interface Nic {
  bridge: string
  vlan: number | null
  /** Only known for containers. */
  ip: string | null
  /** The VLANs a trunk card lets through, such as `10;20`. Older agents leave it out. */
  trunks?: string | null
}

/** A virtual switch of a server, which the guests are plugged into. */
export interface Bridge {
  id: string
  name: string
  node: string
  ports: string[]
  address: string | null
}

/** What one guest sends to another, measured on the Proxmox host. */
export interface Flow {
  source: string
  target: string
  bitsPerSecond: number
}

export interface Guest {
  id: string
  name: string
  kind: GuestKind
  node: string
  status: GuestStatus
  /** Fractions between 0 and 1. A stopped guest has no figures, so they are 0. */
  cpu: number
  memory: number
  disk: number
  downloadBitsPerSecond: number
  uploadBitsPerSecond: number
  /** The owner marked this guest as one that must always run. */
  alwaysOn: boolean
  nics: Nic[]
  /** Proxmox tags, without the one behind alwaysOn. */
  tags: string[]
  /** 0 while the guest is off. */
  uptimeSeconds: number
  /** What it was given; missing or 0 from an older agent. */
  cores?: number
  memoryBytes?: number
  diskBytes?: number
}

/** One Proxmox server (node) of a site. */
export interface ClusterNode {
  name: string
  isOnline: boolean
  uptimeSeconds: number
  /** Fractions between 0 and 1. */
  cpu: number
  memory: number
  threads?: number
  memoryBytes?: number
}

/** A place where guests keep their disks, such as local-lvm or a shared Ceph pool. */
export interface Storage {
  id: string
  name: string
  usedBytes: number
  totalBytes: number
}

/** One place with Proxmox servers: a home, a school or a customer. */
export interface Site {
  id: string
  name: string
  /** Whether the agent in that network reported recently. If not, the figures below are old. */
  agentOnline: boolean
  secondsSinceReport: number
  nodes: ClusterNode[]
  storage: Storage[]
  guests: Guest[]
  bridges: Bridge[]
  flows: Flow[]
  /** Missing until the server has read it once. */
  hardware?: Hardware | null
  attention: AttentionItem[]
}
