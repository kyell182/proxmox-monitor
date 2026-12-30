// The buttons above the map.

import { Panel } from '@xyflow/react'
import { useContext } from 'react'
import type { GroupBy, MapView } from '../build/mapView'
import { LineStyleContext } from '../lines/style/LineStyleContext'
import { LineStyleFields } from '../lines/style/LineStyleFields'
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

function LineChoice() {
  const { style, change } = useContext(LineStyleContext)
  return (
    <details className="map-toolbar__lines">
      <summary>Lijnen</summary>
      <div className="map-toolbar__panel">
        <LineStyleFields style={style} onChange={change} />
      </div>
    </details>
  )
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
      <LineChoice />
    </Panel>
  )
}
