/** What needs a look. The server decides this, so the page, the screens and the e-mails agree. */

export type Severity = 'error' | 'warning'

export type AttentionReason = 'agent_offline' | 'node_offline' | 'always_on_stopped' | 'memory_high' | 'storage_high'
  | 'disk_failing'
  | 'disk_watch'
  | 'pool_degraded'
  | 'pool_errors'
  | 'backup_job_off'
  | 'guest_not_backed_up'
  | 'certificate_expiring'
  | 'guest_expired'
  | 'backup_old'
  /** Only for e-mail rules; the page does not list every guest that is off. */
  | 'guest_stopped'

export interface AttentionItem {
  siteId: string
  siteName: string
  /** Id of the guest or storage, or name of the node. Empty for a problem of the whole site. */
  subjectId: string
  reason: AttentionReason
  severity: Severity
  title: string
  advice: string
}
