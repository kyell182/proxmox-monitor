import { useState } from 'react'
import type { Site } from '../../../sites/site'
import type { MetricKey } from '../../metrics'
import type { Subject } from '../subjects'
import { busiestFirst } from './crowd'

/** The busiest first, as it was when the view opened: live figures would keep moving everything around. */
export function useSteadyOrder(subjects: Subject[], site: Site, metric: MetricKey): Subject[] {
  const [order] = useState(() => busiestFirst(subjects, site, metric).map((subject) => subject.id))
  // What appeared since comes last.
  const placeOf = (id: string) => (order.includes(id) ? order.indexOf(id) : order.length)
  return [...subjects].sort((first, second) => placeOf(first.id) - placeOf(second.id))
}
