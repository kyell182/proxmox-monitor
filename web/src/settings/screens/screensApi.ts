// Talking to /api/settings/screens.

import type { Screen, ScreenSettings } from '../../screens/screen'
import { request } from '../request'

const BASE = '/api/settings/screens'

export const listScreens = () => request<Screen[]>(BASE)

export const saveScreen = (wanted: ScreenSettings, id: string | null) =>
  request<Screen>(id ? `${BASE}/${id}` : BASE, id ? 'PUT' : 'POST', wanted)

export const deleteScreen = (id: string) => request<void>(`${BASE}/${id}`, 'DELETE')

export const issueScreenLink = (id: string) => request<{ token: string }>(`${BASE}/${id}/link`, 'POST')

export const readScreenLink = (id: string) => request<{ token: string }>(`${BASE}/${id}/link`)

export const pairTv = (id: string, code: string) => request<void>(`${BASE}/${id}/pair`, 'POST', { code })

export interface Location {
  id: string
  name: string
  guests?: { tags: string[] }[]
}

export const listLocations = () => request<Location[]>('/api/sites')
