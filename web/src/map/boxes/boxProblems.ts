// Which problems belong to which box.

import type { AttentionItem, AttentionReason } from '../../attention/attention'
import { worstSeverity } from '../../attention/collectAttention'
import type { Site } from '../../sites/site'
import type { BoxProblem } from '../mapTypes'

const GUEST_REASONS: AttentionReason[] = ['always_on_stopped', 'memory_high']
const NODE_REASONS: AttentionReason[] = ['node_offline']

export interface Problems {
  guest: (id: string) => BoxProblem | null
  node: (name: string) => BoxProblem | null
}

function problemOf(items: AttentionItem[]): BoxProblem | null {
  const severity = worstSeverity(items)
  return severity && { severity, notes: items.map(({ title, advice }) => ({ title, advice })) }
}

/** The same problems as the attention list, sorted out per box of the map. */
export function findProblems(site: Site): Problems {
  const about = (id: string, reasons: AttentionReason[]) => problemOf(site.attention.filter((item) => item.subjectId === id && reasons.includes(item.reason)))
  return { guest: (id) => about(id, GUEST_REASONS), node: (name) => about(name, NODE_REASONS) }
}
