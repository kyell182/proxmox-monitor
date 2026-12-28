import { useState } from 'react'
import { request } from '../request'
import { useValue } from '../useValue'

interface Education {
  exercises: boolean
}

const BASE = '/api/settings/education'
const read = () => request<Education | null>(BASE)

/** The functions only a school needs. Only shown when this monitor carries out proposals itself. */
export function EducationSection() {
  const { value, error, reload } = useValue(read)
  const [failure, setFailure] = useState('')
  if (!value && !error) return null

  async function change(exercises: boolean) {
    try {
      await request<Education>(BASE, 'PUT', { exercises })
      setFailure('')
      await reload()
    } catch (problem) {
      setFailure((problem as Error).message)
    }
  }

  return (
    <section className="card">
      <h2>Onderwijs</h2>
      <p className="muted">Alleen nodig op een school. Staat dit aan, dan kan het formulier een script markeren als oefening met bewuste fouten. De controle-AI keurt de fouten in die nieuwe machine dan niet af; wat daarbuiten raakt wel.</p>
      {(error || failure) && <p className="alert">{error || failure}</p>}
      {value && (
        <label className="create__check">
          <input type="checkbox" checked={value.exercises} onChange={(event) => void change(event.target.checked)} />
          Oefeningen met bewuste fouten toelaten
        </label>
      )}
    </section>
  )
}
