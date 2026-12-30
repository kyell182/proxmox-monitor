// The history as the server gives it, and fetching it.

export interface HistoryPoint {
  /** Seconds since 1970. */
  time: number
  /** Fractions between 0 and 1. */
  cpu: number
  memory: number
  storage: number
  downloadBitsPerSecond: number
  uploadBitsPerSecond: number
  /** Missing from an older agent. */
  ioWait?: number | null
  swap?: number | null
}

/** One moment of one server, guest or storage; a figure it does not have is null. */
export interface LinePoint {
  time: number
  cpu: number | null
  memory: number | null
  storage: number | null
  downloadBitsPerSecond: number | null
  uploadBitsPerSecond: number | null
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

export type LinesLoader = (siteId: string, timeframe: Timeframe, subjects: string[]) => Promise<Record<string, LinePoint[]>>

async function getJson(url: string) {
  const response = await fetch(url)
  if (!response.ok) throw new Error(`De server antwoordde met status ${response.status}`)
  return response.json()
}

const historyUrl = (siteId: string) => `/api/sites/${encodeURIComponent(siteId)}/history`

export const fetchHistory: HistoryLoader = async (siteId, timeframe) =>
  (await getJson(`${historyUrl(siteId)}?timeframe=${timeframe}`)).points

export const fetchLines: LinesLoader = async (siteId, timeframe, subjects) => {
  const query = new URLSearchParams([['timeframe', timeframe], ...subjects.map((subject) => ['subject', subject])])
  return (await getJson(`${historyUrl(siteId)}/lines?${query}`)).lines
}
