// Reading with the key of a screen instead of a login.

import type { HistoryLoader, LinesLoader } from '../history/history'
import type { ScreenData } from './screen'

export const INVALID_LINK = 'Deze schermlink is niet (meer) geldig. Maak op de pagina Instellingen een nieuwe.'

async function read(url: string, token: string) {
  const response = await fetch(url, { headers: { Authorization: `Bearer ${token}` } })
  if (response.status === 401) throw new Error(INVALID_LINK)
  if (!response.ok) throw new Error(`De server antwoordde met status ${response.status}`)
  return response.json()
}

export const fetchScreen = (token: string): Promise<ScreenData> => read('/api/screen', token)

export function screenHistory(token: string): HistoryLoader {
  return async (siteId, timeframe) => (await read(`/api/screen/history/${encodeURIComponent(siteId)}?timeframe=${timeframe}`, token)).points
}

export function screenLines(token: string): LinesLoader {
  return async (siteId, timeframe, subjects) => {
    const query = new URLSearchParams([['timeframe', timeframe], ...subjects.map((subject) => ['subject', subject])])
    return (await read(`/api/screen/history/${encodeURIComponent(siteId)}/lines?${query}`, token)).lines
  }
}
