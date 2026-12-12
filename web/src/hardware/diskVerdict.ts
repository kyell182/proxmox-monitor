import type { Disk } from './hardware'

export const WARM_CELSIUS = 55
export const WORN_PERCENT = 10
const HEALTHY_ANSWERS = ['PASSED', 'OK']

export type DiskLevel = 'bad' | 'watch' | 'good' | 'unknown'

export interface DiskVerdict {
  level: DiskLevel
  reasons: string[]
}

function failures(disk: Disk): string[] {
  const failed = !HEALTHY_ANSWERS.includes(disk.health) && disk.health !== 'UNKNOWN'
  return [
    failed ? 'SMART meldt een fout' : '',
    disk.unreadableSectors ? `${disk.unreadableSectors} onleesbare blokken` : '',
    disk.pendingSectors ? `${disk.pendingSectors} twijfelachtige blokken` : '',
  ].filter(Boolean)
}

function worries(disk: Disk): string[] {
  return [
    disk.reallocatedSectors ? `${disk.reallocatedSectors} vervangen blokken` : '',
    (disk.temperature ?? 0) >= WARM_CELSIUS ? `${disk.temperature} °C is te warm` : '',
    disk.lifeLeftPercent !== null && disk.lifeLeftPercent < WORN_PERCENT ? `nog ${disk.lifeLeftPercent}% levensduur` : '',
  ].filter(Boolean)
}

/** Stricter than the disk's own "PASSED", which stays green until it is far too late. */
export function judgeDisk(disk: Disk): DiskVerdict {
  const bad = failures(disk)
  if (bad.length > 0) return { level: 'bad', reasons: [...bad, ...worries(disk)] }
  const watch = worries(disk)
  if (watch.length > 0) return { level: 'watch', reasons: watch }
  const tellsNothing = !HEALTHY_ANSWERS.includes(disk.health) && disk.temperature === null
  return { level: tellsNothing ? 'unknown' : 'good', reasons: [] }
}
