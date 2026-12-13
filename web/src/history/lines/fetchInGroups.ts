import type { LinePoint } from '../history'
/** The most the server answers for in one request (`MAX_LINES` in server/history/routes.py). */
const LINES_PER_REQUEST = 8

type Lines = Record<string, LinePoint[]>

/** The server answers for a few subjects at a time, so a longer list is asked in parts. */
export async function fetchInGroups(subjects: string[], load: (group: string[]) => Promise<Lines>): Promise<Lines> {
  const groups = Array.from({ length: Math.ceil(subjects.length / LINES_PER_REQUEST) }, (_, index) =>
    subjects.slice(index * LINES_PER_REQUEST, (index + 1) * LINES_PER_REQUEST),
  )
  return Object.assign({}, ...(await Promise.all(groups.map(load))))
}
