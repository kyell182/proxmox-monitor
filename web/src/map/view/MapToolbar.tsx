import { Panel } from '@xyflow/react'
import type { GroupBy, MapView } from '../build/mapView'
import { MapSearch } from './MapSearch'
import './toolbar.css'

const GROUPINGS: [GroupBy, string][] = [
  ['none', 'Niet groeperen'],
  ['vlan', 'Per VLAN'],
  ['tag', 'Per tag'],
]

interface Props {
  view: MapView
  onViewChange: (wanted: Partial<MapView>) => void
  query: string
  matches: string[]
  onQueryChange: (query: string) => void
}

export function MapToolbar({ view, onViewChange, query, matches, onQueryChange }: Props) {
  return (
    <Panel position="top-right" className="map-toolbar">
      <MapSearch query={query} matches={matches} onChange={onQueryChange} />
      <select aria-label="Groeperen" value={view.groupBy} onChange={(event) => onViewChange({ groupBy: event.target.value as GroupBy })}>
        {GROUPINGS.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
      </select>
      <label>
        <input type="checkbox" checked={view.hideStopped} onChange={(event) => onViewChange({ hideStopped: event.target.checked })} />
        Verberg uitgeschakelde
      </label>
    </Panel>
  )
}
