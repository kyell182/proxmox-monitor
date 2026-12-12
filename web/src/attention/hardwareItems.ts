import { judgeDisk } from '../hardware/diskVerdict'
import type { Disk, Hardware, Pool } from '../hardware/hardware'
import type { AttentionReason, Severity } from './attention'

const CERTIFICATE_WARNING_DAYS = 30
const MILLISECONDS_PER_DAY = 86_400_000

export interface Finding {
  subject: { id: string; name: string }
  reason: AttentionReason
  severity: Severity
  value?: number
  detail?: string
}

function diskFindings(disk: Disk): Finding[] {
  const { level, reasons } = judgeDisk(disk)
  if (level !== 'bad' && level !== 'watch') return []
  const subject = { id: `${disk.node}${disk.device}`, name: `${disk.device.replace('/dev/', '')} (${disk.model})` }
  const severity = level === 'bad' ? 'error' : 'warning'
  return [{ subject, reason: level === 'bad' ? 'disk_failing' : 'disk_watch', severity, detail: reasons.join(', ') }]
}

function poolFindings(pool: Pool): Finding[] {
  const subject = { id: `${pool.node}/${pool.name}`, name: pool.name }
  const degraded: Finding[] = pool.health === 'ONLINE' ? [] : [{ subject, reason: 'pool_degraded', severity: 'error', detail: pool.health }]
  const corrupt: Finding[] = pool.dataErrors ? [{ subject, reason: 'pool_errors', severity: 'error', value: pool.dataErrors }] : []
  return [...degraded, ...corrupt]
}

function backupFindings(hardware: Hardware): Finding[] {
  const off: Finding[] = hardware.backupJobs
    .filter((job) => !job.isEnabled)
    .map((job) => ({ subject: { id: job.id, name: job.storage }, reason: 'backup_job_off', severity: 'warning' }))
  if (hardware.withoutBackup.length === 0) return off
  const subject = { id: 'without-backup', name: hardware.withoutBackup.join(', ') }
  return [...off, { subject, reason: 'guest_not_backed_up', severity: 'warning' }]
}

function certificateFindings(hardware: Hardware, now: number): Finding[] {
  return hardware.nodes.flatMap((node) => {
    if (node.certificateExpiresAt === null) return []
    const days = Math.floor((node.certificateExpiresAt * 1000 - now) / MILLISECONDS_PER_DAY)
    const subject = { id: node.node, name: node.node }
    return days < CERTIFICATE_WARNING_DAYS ? [{ subject, reason: 'certificate_expiring' as const, severity: 'warning' as const, value: days }] : []
  })
}

export function hardwareFindings(hardware: Hardware, now = Date.now()): Finding[] {
  return [
    ...hardware.disks.flatMap(diskFindings),
    ...hardware.pools.flatMap(poolFindings),
    ...backupFindings(hardware),
    ...certificateFindings(hardware, now),
  ]
}
