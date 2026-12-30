// Explains the colours and lines of the map.

import { Panel } from '@xyflow/react'
import { useState } from 'react'
import './legend.css'

const STORAGE_KEY = 'proxmox-monitor.map-legend'
const OPEN = 'open'

const LINES: [sample: string, text: string][] = [
  ['line', 'Grijze lijn: verkeer zonder VLAN'],
  ['vlan', 'Gekleurde lijn: een VLAN'],
  ['trunk', 'Trunk: één kaart met meerdere VLAN’s'],
  ['flow', 'Paarse boog: wie met wie praat (alleen met de teller op de server)'],
]

const BOXES: [sample: string, text: string][] = [
  ['error', 'Rood en pulserend: fout'],
  ['warning', 'Oranje: waarschuwing'],
  ['off', 'Gestippeld en dof: staat uit'],
]

function Items({ items }: { items: [string, string][] }) {
  return (
    <ul>
      {items.map(([sample, text]) => (
        <li key={sample}>
          <span className={`map-legend__sample map-legend__sample--${sample}`} aria-hidden="true" />
          {text}
        </li>
      ))}
    </ul>
  )
}

/** What the lines and colours mean. Folded away until the person opens it, and remembered. */
export function MapLegend() {
  const [isOpen, setIsOpen] = useState(() => localStorage.getItem(STORAGE_KEY) === OPEN)
  const toggle = () => {
    localStorage.setItem(STORAGE_KEY, isOpen ? '' : OPEN)
    setIsOpen(!isOpen)
  }
  return (
    <Panel position="top-left" className="map-legend">
      <button className="small" aria-expanded={isOpen} onClick={toggle}>{isOpen ? 'Verberg legenda' : 'Legenda'}</button>
      {isOpen && (
        <section aria-label="Legenda">
          <Items items={LINES} />
          <Items items={BOXES} />
          <p className="muted">↓ download en ↑ upload bewegen apart. Hoe dikker en sneller, hoe drukker vergeleken met de drukste machine op de kaart.</p>
        </section>
      )}
    </Panel>
  )
}
