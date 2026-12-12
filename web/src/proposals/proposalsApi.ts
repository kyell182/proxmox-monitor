export interface Proposal {
  id: string
  names: string[]
  /** Label and value of everything that will happen, written by the server. */
  changes: [string, string][]
  warnings: string[]
  needsPassword: boolean
  askedBy: string
  createdAt: number
  state: 'waiting' | 'running' | 'done' | 'failed' | 'rejected' | 'expired'
  approvedBy: string | null
  results: { name: string; vmid: number | null; ok: boolean; message: string }[]
}

export type Decision = { kind: 'approve'; password: string } | { kind: 'reject' }

/** Null when AI actions are off, or this user may not decide about them. */
export async function fetchProposals(): Promise<Proposal[] | null> {
  const response = await fetch('/api/proposals')
  if (!response.ok) return null
  const proposals = await response.json()
  return Array.isArray(proposals) ? proposals : null
}

export async function sendDecision(id: string, decision: Decision): Promise<void> {
  const response = await fetch(`/api/proposals/${id}/${decision.kind}`, {
    method: 'POST',
    // The header tells the server that the click came from this page.
    headers: { 'X-Requested-By': 'proxmox-monitor', 'Content-Type': 'application/json' },
    body: decision.kind === 'approve' ? JSON.stringify({ password: decision.password }) : undefined,
  })
  if (response.ok) return
  const detail = (await response.json().catch(() => null))?.detail
  throw new Error(typeof detail === 'string' ? detail : `De server antwoordde met status ${response.status}`)
}
