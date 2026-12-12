export type Severity = 'error' | 'warning'

export type AttentionReason = 'agent_offline' | 'node_offline' | 'always_on_stopped' | 'memory_high' | 'storage_high'
  | 'disk_failing'
  | 'disk_watch'
  | 'pool_degraded'
  | 'pool_errors'
  | 'backup_job_off'
  | 'guest_not_backed_up'
  | 'certificate_expiring'

export interface AttentionItem {
  siteId: string
  siteName: string
  /** Id of the guest or storage, or name of the node. Empty for a problem of the whole site. */
  subjectId: string
  /** Its name, to show. */
  subjectName: string
  reason: AttentionReason
  severity: Severity
  /** The fill level as a fraction for memory and disk, else 0. */
  value: number
  /** Extra words for the sentence, such as what is wrong with a disk. */
  detail?: string
}
