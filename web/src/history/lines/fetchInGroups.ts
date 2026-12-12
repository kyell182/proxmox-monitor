import type { LinePoint } from '../history'
import { SLOT_COUNT } from './selection'

type Lines = Record<string, LinePoint[]>

/** The server answers for a few subjects at a time, so a longer list is asked in parts. */
export async function fetchInGroups(subjects: string[], load: (group: string[]) => Promise<Lines>): Promise<Lines> {
  const groups = Array.from({ length: Math.ceil(subjects.length / SLOT_COUNT) }, (_, index) =>
    subjects.slice(index * SLOT_COUNT, (index + 1) * SLOT_COUNT),
  )
  return Object.assign({}, ...(await Promise.all(groups.map(load))))
}
