import type { Guest, Site } from '../../../sites/site'
import type { MetricKey } from '../../metrics'
import type { Subject } from '../subjects'

/** Up to this many everything is simply shown; above it there is a list to choose from, or a handful of charts at a time. */
export const CROWD = 12

const GUEST_VALUES: Record<MetricKey, (guest: Guest) => number> = {
  cpu: (guest) => guest.cpu,
  memory: (guest) => guest.memory,
  traffic: (guest) => guest.downloadBitsPerSecond + guest.uploadBitsPerSecond,
  storage: () => 0,
}

/** What every server, guest and storage does right now, which is known without asking for any history. */
function valuesNow(site: Site, metric: MetricKey): Map<string, number> {
  return new Map([
    ...site.guests.map((guest) => [guest.id, guest.status === 'running' ? GUEST_VALUES[metric](guest) : -1] as const),
    ...site.nodes.map((node) => [`node/${node.name}`, metric === 'memory' ? node.memory : node.cpu] as const),
    ...site.storage.map((storage) => [`storage/${storage.id}`, storage.totalBytes ? storage.usedBytes / storage.totalBytes : 0] as const),
  ])
}

/** The busiest first, so that a cut-off list still holds what matters; what is off comes last. */
export function busiestFirst(subjects: Subject[], site: Site, metric: MetricKey): Subject[] {
  const values = valuesNow(site, metric)
  return [...subjects].sort((first, second) => (values.get(second.id) ?? 0) - (values.get(first.id) ?? 0))
}

export function matching(subjects: Subject[], query: string): Subject[] {
  const wanted = query.trim().toLowerCase()
  return wanted ? subjects.filter((subject) => subject.label.toLowerCase().includes(wanted)) : subjects
}
