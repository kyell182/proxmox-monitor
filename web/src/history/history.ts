export interface HistoryPoint {
  /** Seconds since 1970. */
  time: number
  /** Fractions between 0 and 1. */
  cpu: number
  memory: number
  storage: number
  downloadBitsPerSecond: number
  uploadBitsPerSecond: number
}

/** The periods Proxmox keeps: the last hour and day per minute, a week and a month per half hour, a year per six hours. */
export type Timeframe = 'hour' | 'day' | 'week' | 'month' | 'year'

export const TIMEFRAMES: { value: Timeframe; label: string; hours: number }[] = [
  { value: 'hour', label: 'Uur', hours: 1 },
  { value: 'day', label: 'Dag', hours: 24 },
  { value: 'week', label: 'Week', hours: 24 * 7 },
  { value: 'month', label: 'Maand', hours: 24 * 30 },
  { value: 'year', label: 'Jaar', hours: 24 * 365 },
]

export type HistoryLoader = (siteId: string, timeframe: Timeframe) => Promise<HistoryPoint[]>

export const fetchHistory: HistoryLoader = async (siteId, timeframe) => {
  const response = await fetch(`/api/sites/${encodeURIComponent(siteId)}/history?timeframe=${timeframe}`)
  if (!response.ok) throw new Error(`De server antwoordde met status ${response.status}`)
  return (await response.json()).points
}
