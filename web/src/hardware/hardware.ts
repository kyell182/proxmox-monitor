/** Disks, pools, backups and server facts of a site. It is read every few minutes, not every few seconds. */

export type DiskLevel = 'bad' | 'watch' | 'good' | 'unknown'

/** Judged by the server, stricter than the disk's own "PASSED". */
export interface DiskVerdict {
  level: DiskLevel
  reasons: string[]
}

export interface Disk {
  node: string
  device: string
  model: string
  serial: string
  sizeBytes: number
  kind: string
  health: string
  /** Null when the disk does not tell, as is usual for USB disks. */
  temperature: number | null
  powerOnHours: number | null
  lifeLeftPercent: number | null
  reallocatedSectors: number | null
  pendingSectors: number | null
  unreadableSectors: number | null
  verdict: DiskVerdict
}

export interface Pool {
  node: string
  name: string
  health: string
  usedBytes: number
  sizeBytes: number
  dataErrors: number
  hasRedundancy: boolean
  message: string
}

export interface NodeInfo {
  node: string
  cpuModel: string
  cpuThreads: number
  memoryBytes: number
  swapUsed: number
  rootUsed: number
  loadAverage: number
  version: string
  kernel: string
  failedServices: string[]
  certificateExpiresAt: number | null
}

export interface BackupJob {
  id: string
  schedule: string
  storage: string
  isEnabled: boolean
}

export interface FailedTask {
  node: string
  kind: string
  target: string
  startedAt: number
  message: string
  redoneAt: number | null
}

export interface Hardware {
  nodes: NodeInfo[]
  disks: Disk[]
  pools: Pool[]
  backupJobs: BackupJob[]
  withoutBackup: string[]
  skippedBackup: string[]
  failedTasks: FailedTask[]
}
