import type { AttentionItem, AttentionReason } from '../../attention/attention'
import { describeAttention } from '../../attention/describeAttention'
import { findAttention, worstSeverity } from '../../attention/findAttention'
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
  return severity && { severity, notes: items.map(describeAttention) }
}

/** The same problems as the attention list, sorted out per box of the map. */
export function findProblems(site: Site): Problems {
  const items = findAttention([site])
  const about = (id: string, reasons: AttentionReason[]) => problemOf(items.filter((item) => item.subjectId === id && reasons.includes(item.reason)))
  return { guest: (id) => about(id, GUEST_REASONS), node: (name) => about(name, NODE_REASONS) }
}
