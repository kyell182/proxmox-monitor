// Proposals as the server gives them, and deciding about them.

export type Verdict = 'goed' | 'twijfel' | 'afgekeurd'

/** What the second AI thought of a proposal. */
export interface Review {
  verdict: Verdict
  judgements: { criterion: string; verdict: Verdict; reason: string }[]
  model: string
}

export interface Proposal {
  id: string
  names: string[]
  /** Label and value of everything that will happen, written by the server. */
  changes: [string, string][]
  warnings: string[]
  needsPassword: boolean
  allowsUsername: boolean
  /** A new VM has no root to log in with. */
  requiresUsername?: boolean
  /** Runs as root in the new machines; empty without one. */
  script: string
  /** For something risky: the machine name the person has to type. */
  confirmName: string | null
  askedBy: string
  /** Where it will happen; empty when the monitor could not tell. */
  location?: string
  createdAt: number
  startedAt?: number
  state: 'waiting' | 'running' | 'done' | 'failed' | 'rejected' | 'expired' | 'blocked'
  /** Missing while reviewing is off. */
  review?: Review | null
  approvedBy: string | null
  /** The machines being worked on, each with what is being done. */
  busy?: Record<string, string>
  /** All steps one machine goes through. */
  steps?: string[]
  results: { name: string; vmid: number | null; ok: boolean; message: string; output: string; address?: string; console?: string }[]
}

/** Made by the monitor for one machine; shown once. */
export interface Account {
  machine: string
  username: string
  password: string
}

export type Decision =
  | { kind: 'approve'; username: string; password: string; rootPassword: string; confirmName: string; perMachine?: boolean; usernames?: string[] }
  | { kind: 'reject' }

/** Null when AI actions are off, or this user may not decide about them. */
export async function fetchProposals(): Promise<Proposal[] | null> {
  const response = await fetch('/api/proposals')
  if (!response.ok) return null
  const proposals = await response.json()
  return Array.isArray(proposals) ? proposals : null
}

export async function sendDecision(id: string, { kind, ...answers }: Decision & Partial<Record<string, unknown>>): Promise<Account[]> {
  const response = await fetch(`/api/proposals/${id}/${kind}`, {
    method: 'POST',
    // The header tells the server that the click came from this page.
    headers: { 'X-Requested-By': 'proxmox-monitor', 'Content-Type': 'application/json' },
    body: kind === 'approve' ? JSON.stringify(answers) : undefined,
  })
  if (response.ok) return kind === 'approve' ? ((await response.json().catch(() => null))?.accounts ?? []) : []
  const detail = (await response.json().catch(() => null))?.detail
  throw new Error(typeof detail === 'string' ? detail : `De server antwoordde met status ${response.status}`)
}
