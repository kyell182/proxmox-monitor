// Which features are on.

import { request } from '../request'

export interface Feature {
  title: string
  isOn: boolean
  /** What it does when on; how to turn it on when off. */
  note: string
}

export const readOverview = () => request<Feature[]>('/api/settings/overview')
