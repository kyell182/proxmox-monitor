import type { ClusterNode, Guest, Site, Storage } from '../sites/site'
import { storageFraction } from '../sites/summarizeSite'
import type { AttentionItem, AttentionReason, Severity } from './attention'
import { hardwareFindings, type Finding } from './hardwareItems'
import { FULL_WARNING_FRACTION } from './limits'

interface Subject {
  id: string
  name: string
}

const WHOLE_SITE: Subject = { id: '', name: '' }

function itemFor(site: Site, subject: Subject, reason: AttentionReason, severity: Severity, value = 0): AttentionItem {
  return { siteId: site.id, siteName: site.name, subjectId: subject.id, subjectName: subject.name, reason, severity, value }
}

function guestItems(site: Site, guest: Guest): AttentionItem[] {
  if (guest.status === 'stopped') {
    return guest.alwaysOn ? [itemFor(site, guest, 'always_on_stopped', 'error')] : []
  }
  // A guest's own disk is not checked: Proxmox reports 0 for VMs without guest agent. Storage is checked instead.
  if (guest.memory >= FULL_WARNING_FRACTION) return [itemFor(site, guest, 'memory_high', 'warning', guest.memory)]
  return []
}

function nodeItems(site: Site, node: ClusterNode): AttentionItem[] {
  return node.isOnline ? [] : [itemFor(site, { id: node.name, name: node.name }, 'node_offline', 'error')]
}

function storageItems(site: Site, storage: Storage): AttentionItem[] {
  const fraction = storageFraction(storage)
  return fraction >= FULL_WARNING_FRACTION ? [itemFor(site, storage, 'storage_high', 'warning', fraction)] : []
}

function fromFinding(site: Site, { subject, reason, severity, value, detail }: Finding): AttentionItem {
  return { ...itemFor(site, subject, reason, severity, value), detail }
}

function siteItems(site: Site): AttentionItem[] {
  // Figures of a silent site are old, so only the silence itself is worth reporting.
  if (!site.agentOnline) return [itemFor(site, WHOLE_SITE, 'agent_offline', 'error')]
  return [
    ...site.nodes.flatMap((node) => nodeItems(site, node)),
    ...site.storage.flatMap((storage) => storageItems(site, storage)),
    ...site.guests.flatMap((guest) => guestItems(site, guest)),
    ...(site.hardware ? hardwareFindings(site.hardware).map((finding) => fromFinding(site, finding)) : []),
  ]
}

/** Everything that needs a look, errors first. */
export function findAttention(sites: Site[]): AttentionItem[] {
  const items = sites.flatMap(siteItems)
  return items.sort((a, b) => Number(b.severity === 'error') - Number(a.severity === 'error'))
}

export function worstSeverity(items: AttentionItem[]): Severity | null {
  if (items.some((item) => item.severity === 'error')) return 'error'
  return items.length > 0 ? 'warning' : null
}
