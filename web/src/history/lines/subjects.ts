// Everything of which a line can be drawn.

import { formatBytes, formatCount } from '../../shared/formatFigures'
import type { Site } from '../../sites/site'
import type { HistoryPoint } from '../history'
import type { Metric, MetricKey, SubjectGroup } from '../metrics'

export const TOTAL = 'total'
export const EXTRA = 'extra'

/** Something of which a line can be drawn: the whole site, a server, a guest or a storage. */
export interface Subject {
  id: string
  label: string
  group: 'total' | 'extra' | SubjectGroup
  bytes?: number
  units?: string
  /** Which part of the whole location this is, from 0 to 1; only where lines can be added up. */
  share?: number
}

interface Given {
  memoryBytes?: number
  totalBytes?: number
  units?: string
}

/** Older agents send no totals: then there is simply nothing to show. */
function capacityOf(metric: MetricKey, given: Given): Pick<Subject, 'bytes' | 'units'> {
  if (metric === 'cpu') return { units: given.units }
  if (metric === 'memory') return { bytes: given.memoryBytes || undefined }
  if (metric === 'storage') return { bytes: given.totalBytes || undefined }
  return {}
}

const counted = (count: number | undefined, unit: string) => (count ? formatCount(count, unit) : undefined)

const sum = (values: (number | undefined)[]) => values.reduce<number>((total, value) => total + (value ?? 0), 0)

function totalCapacity(site: Site, metric: MetricKey) {
  const online = site.nodes.filter((node) => node.isOnline)
  return capacityOf(metric, {
    units: counted(sum(online.map((node) => node.threads)), 'thread'),
    memoryBytes: sum(online.map((node) => node.memoryBytes)),
    totalBytes: sum(site.storage.map((storage) => storage.totalBytes)),
  })
}

const PER_GROUP: Record<SubjectGroup, (site: Site, metric: MetricKey) => Subject[]> = {
  node: (site, metric) =>
    site.nodes.map((node) => ({ id: `node/${node.name}`, label: node.name, group: 'node', share: shareOf(site, metric, node), ...capacityOf(metric, { memoryBytes: node.memoryBytes, units: counted(node.threads, 'thread') }) })),
  guest: (site, metric) =>
    site.guests.map((guest) => ({ id: guest.id, label: guest.name, group: 'guest', share: shareOf(site, metric, { cores: guest.cores, memoryBytes: guest.memoryBytes }), ...capacityOf(metric, { memoryBytes: guest.memoryBytes, units: counted(guest.cores, 'core') }) })),
  storage: (site, metric) =>
    site.storage.map((storage) => ({ id: `storage/${storage.id}`, label: storage.id, group: 'storage', share: shareOf(site, metric, storage), ...capacityOf(metric, storage) })),
}

/** How big something is for this metric, in threads or bytes; 0 when that does not apply. */
function sizeOf(metric: MetricKey, given: { threads?: number; cores?: number; memoryBytes?: number; totalBytes?: number }): number {
  if (metric === 'cpu') return given.threads ?? given.cores ?? 0
  if (metric === 'memory') return given.memoryBytes ?? 0
  if (metric === 'storage') return given.totalBytes ?? 0
  return 0
}

function wholeSize(site: Site, metric: MetricKey): number {
  const online = site.nodes.filter((node) => node.isOnline)
  return sizeOf(metric, {
    threads: sum(online.map((node) => node.threads)),
    memoryBytes: sum(online.map((node) => node.memoryBytes)),
    totalBytes: sum(site.storage.map((storage) => storage.totalBytes)),
  })
}

function shareOf(site: Site, metric: MetricKey, part: Parameters<typeof sizeOf>[1]): number | undefined {
  const size = sizeOf(metric, part)
  const whole = wholeSize(site, metric)
  return size && whole ? size / whole : undefined
}

export function buildSubjects(site: Site, metric: Metric, totals: HistoryPoint[]): Subject[] {
  const whole: Subject[] = [{ id: TOTAL, label: 'Totaal', group: 'total', ...totalCapacity(site, metric.key) }]
  const extra = metric.extra
  if (extra && totals.some((point) => point[extra.quantity as keyof HistoryPoint] != null)) {
    whole.push({ id: EXTRA, label: extra.label, group: 'extra' })
  }
  return [...whole, ...metric.groups.flatMap((group) => PER_GROUP[group](site, metric.key))]
}

/** `Intel(R) Core(TM) i7-3770K CPU @ 3.50GHz` is read as `Intel Core i7-3770K`. */
function shortModel(model: string): string {
  return model.replace(/\((R|TM)\)/gi, '').replace(/\s+CPU\b|\s*@.*$/g, '').trim()
}

/** One sentence with what the site has in total, or null when there is nothing to say. */
export function describeCapacity(site: Site, metric: MetricKey): string | null {
  const { units, bytes } = totalCapacity(site, metric)
  if (units) {
    const models = [...new Set(site.hardware?.nodes.map((node) => shortModel(node.cpuModel)) ?? [])]
    return `In totaal ${units}${models.length ? ` (${models.join(', ')})` : ''}`
  }
  if (!bytes) return null
  return `In totaal ${formatBytes(bytes)} ${metric === 'memory' ? 'geheugen' : 'opslag'}`
}
