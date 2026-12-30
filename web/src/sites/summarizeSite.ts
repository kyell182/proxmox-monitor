// Totals of a location.

import type { Guest, Site, Storage } from './site'

export interface SiteSummary {
  running: number
  stopped: number
  /** Average over the guests that run, as a fraction; 0 when nothing runs. */
  cpu: number
  memory: number
  /** Used share of all storage of the site together. */
  storage: number
  downloadBitsPerSecond: number
  uploadBitsPerSecond: number
}

function average(values: number[]): number {
  if (values.length === 0) return 0
  return values.reduce((sum, value) => sum + value, 0) / values.length
}

function sum(guests: Guest[], pick: (guest: Guest) => number): number {
  return guests.reduce((total, guest) => total + pick(guest), 0)
}

export function storageFraction(storage: Storage): number {
  return storage.totalBytes === 0 ? 0 : storage.usedBytes / storage.totalBytes
}

function totalStorageFraction(storage: Storage[]): number {
  const total = storage.reduce((sum, item) => sum + item.totalBytes, 0)
  const used = storage.reduce((sum, item) => sum + item.usedBytes, 0)
  return total === 0 ? 0 : used / total
}

export function summarizeSite(site: Site): SiteSummary {
  const running = site.guests.filter((guest) => guest.status === 'running')
  return {
    running: running.length,
    stopped: site.guests.length - running.length,
    cpu: average(running.map((guest) => guest.cpu)),
    memory: average(running.map((guest) => guest.memory)),
    storage: totalStorageFraction(site.storage),
    downloadBitsPerSecond: sum(running, (guest) => guest.downloadBitsPerSecond),
    uploadBitsPerSecond: sum(running, (guest) => guest.uploadBitsPerSecond),
  }
}
