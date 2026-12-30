// Talking to /api/pair.

export interface PairingCode {
  code: string
  secret: string
}

export async function openPairing(): Promise<PairingCode> {
  const response = await fetch('/api/pair', { method: 'POST' })
  if (!response.ok) throw new Error(`De server antwoordde met status ${response.status}`)
  return response.json()
}

/** The key of the screen once somebody typed the code, or `expired` when a new code is needed. */
export async function askPairing(secret: string): Promise<string | null | 'expired'> {
  const response = await fetch('/api/pair', { headers: { Authorization: `Bearer ${secret}` } })
  if (response.status === 404) return 'expired'
  if (!response.ok) throw new Error(`De server antwoordde met status ${response.status}`)
  return (await response.json()).token
}
