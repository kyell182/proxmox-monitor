// What of the map is shown and how it is grouped.

import type { Site } from '../../sites/site'

export type GroupBy = 'none' | 'vlan' | 'tag'

export interface MapView {
  groupBy: GroupBy
  hideStopped: boolean
}

export const PLAIN_VIEW: MapView = { groupBy: 'none', hideStopped: false }

// Above this one column of guests gets so tall that the whole map turns unreadably small.
const GROUP_FROM_GUESTS = 15

export function defaultView(site: Site): MapView {
  return { ...PLAIN_VIEW, groupBy: site.guests.length >= GROUP_FROM_GUESTS ? 'vlan' : 'none' }
}
