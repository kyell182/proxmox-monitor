// Picks the location the questions are about.

import type { AssistantLocation } from './assistantApi'
import type { LocationChoice } from './useLocationChoice'

export function LocationSelect({ locations, location, choose }: { locations: AssistantLocation[] } & LocationChoice) {
  if (locations.length === 0) return null
  const hasProposals = locations.some((item) => item.canPropose)
  const isElsewhere = hasProposals && !locations.find((item) => item.id === location)?.canPropose
  return (
    <>
      <select className="assistant__model" aria-label="Locatie" value={location} disabled={locations.length < 2}
        onChange={(event) => choose(event.target.value)}>
        {locations.length > 1 && <option value="">Alle locaties</option>}
        {locations.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}
      </select>
      {isElsewhere && <span className="muted assistant__hint">Hier alleen vragen, niets voorstellen.</span>}
    </>
  )
}
