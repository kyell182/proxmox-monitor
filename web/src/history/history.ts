export interface HistoryPoint {
  /** Seconds since 1970. */
  time: number
  /** Fractions between 0 and 1. */
  cpu: number
  memory: number
  storage: number
  downloadBitsPerSecond: number
  uploadBitsPerSecond: number
  guestsRunning: number
}

export type HistoryLoader = (siteId: string, hours: number) => Promise<HistoryPoint[]>

export const fetchHistory: HistoryLoader = async (siteId, hours) => {
  const response = await fetch(`/api/sites/${encodeURIComponent(siteId)}/history?hours=${hours}`)
  if (!response.ok) throw new Error(`De server antwoordde met status ${response.status}`)
  return (await response.json()).points
}
