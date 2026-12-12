import type { Site } from '../sites/site'
import type { AttentionItem, Severity } from './attention'

/** The problems of all sites together, errors first. */
export function collectAttention(sites: Site[]): AttentionItem[] {
  const items = sites.flatMap((site) => site.attention)
  return items.sort((a, b) => Number(b.severity === 'error') - Number(a.severity === 'error'))
}

export function worstSeverity(items: AttentionItem[]): Severity | null {
  if (items.some((item) => item.severity === 'error')) return 'error'
  return items.length > 0 ? 'warning' : null
}
