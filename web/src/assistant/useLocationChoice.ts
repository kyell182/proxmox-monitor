// Which location the assistant is asked about.

import { useState } from 'react'
import type { AssistantLocation } from './assistantApi'

export interface LocationChoice {
  /** The id of the location the questions are about; empty for all of them. */
  location: string
  choose: (id: string) => void
}

/** Follows the location on the page, until another one is picked in the window. */
export function useLocationChoice(locations: AssistantLocation[], viewed: string | null): LocationChoice {
  const [picked, setPicked] = useState<{ viewed: string | null; location: string } | null>(null)
  const followed = picked && picked.viewed === viewed ? picked.location : (viewed ?? '')
  const location = locations.length === 1 ? locations[0].id : followed
  return { location, choose: (id) => setPicked({ viewed, location: id }) }
}
