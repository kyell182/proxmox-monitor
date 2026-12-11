export type Severity = 'error' | 'warning'

export type AttentionReason = 'agent_offline' | 'node_offline' | 'always_on_stopped' | 'memory_high' | 'storage_high'

export interface AttentionItem {
  siteId: string
  siteName: string
  /** The guest, node or storage the problem is about. Empty for a problem of the whole site. */
  subjectName: string
  reason: AttentionReason
  severity: Severity
  /** The fill level as a fraction for memory and disk, else 0. */
  value: number
}
