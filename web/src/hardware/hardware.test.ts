import { describe, expect, it } from 'vitest'
import { findAttention } from '../attention/findAttention'
import { SAMPLE_SITES } from '../sites/sampleSites'
import { judgeDisk } from './diskVerdict'
import type { Disk, Hardware } from './hardware'

const disk: Disk = {
  node: 'pve1', device: '/dev/sdb', model: 'ST3000', serial: 'W1', sizeBytes: 3e12, kind: 'hdd', health: 'PASSED',
  temperature: 31, powerOnHours: 100, lifeLeftPercent: null, reallocatedSectors: 0, pendingSectors: 0, unreadableSectors: 0,
}

describe('judgeDisk', () => {
  it('condemns a disk with unreadable blocks, although it says PASSED', () => {
    expect(judgeDisk({ ...disk, unreadableSectors: 550 })).toEqual({ level: 'bad', reasons: ['550 onleesbare blokken'] })
  })

  it('watches a warm or worn disk', () => {
    expect(judgeDisk({ ...disk, temperature: 60 }).level).toBe('watch')
    expect(judgeDisk({ ...disk, lifeLeftPercent: 5 }).level).toBe('watch')
  })

  it('knows nothing about a disk that tells nothing', () => {
    expect(judgeDisk({ ...disk, health: 'UNKNOWN', temperature: null }).level).toBe('unknown')
  })
})

describe('hardware problems', () => {
  const hardware: Hardware = {
    nodes: [],
    disks: [{ ...disk, unreadableSectors: 2 }],
    pools: [{ node: 'pve1', name: 'mpool', health: 'ONLINE', usedBytes: 1, sizeBytes: 2, dataErrors: 143, hasRedundancy: false, message: '' }],
    backupJobs: [{ id: 'j1', schedule: '02:30', storage: 'nas', isEnabled: false }],
    withoutBackup: ['updater'],
    failedTasks: [],
  }

  it('lists the disk, the pool and the backups with the other points of attention', () => {
    const site = { ...SAMPLE_SITES[0], guests: [], storage: [], hardware }
    expect(findAttention([site]).map((item) => item.reason)).toEqual(['disk_failing', 'pool_errors', 'backup_job_off', 'guest_not_backed_up'])
  })
})
