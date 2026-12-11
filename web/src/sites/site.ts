export type GuestKind = 'vm' | 'container'
export type GuestStatus = 'running' | 'stopped'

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
}

/** One Proxmox server (node) of a site. */
export interface ClusterNode {
  name: string
  isOnline: boolean
  uptimeSeconds: number
  /** Fractions between 0 and 1. */
  cpu: number
  memory: number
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
}
