import { useState, type FormEvent } from 'react'
import type { Screen, ScreenSettings } from '../../screens/screen'
import { ScreenFields } from './ScreenFields'
import { ScreenPreview } from './ScreenPreview'
import { saveScreen } from './screensApi'

const NEW_SCREEN: ScreenSettings = { name: '', panels: ['attention', 'locations'], siteIds: [], rotateSeconds: 0, zoomPercent: 125, theme: 'dark', palette: 'default', historyPeriod: 'day' }

interface ScreenFormProps {
  screen: Screen | null
  locations: { id: string; name: string }[]
  onSaved: (saved: Screen) => void
  onCancel: () => void
}

export function ScreenForm({ screen, locations, onSaved, onCancel }: ScreenFormProps) {
  const [fields, setFields] = useState<ScreenSettings>(screen ?? NEW_SCREEN)
  const [error, setError] = useState<string | null>(null)
  const submit = async (event: FormEvent) => {
    event.preventDefault()
    if (fields.panels.length === 0) return setError('Kies minstens één onderdeel')
    try {
      onSaved(await saveScreen(fields, screen?.id ?? null))
    } catch (failure) {
      setError((failure as Error).message)
    }
  }
  return (
    <form className="form settings__form" onSubmit={submit}>
      <h3>{screen ? `${screen.name} wijzigen` : 'Nieuw scherm'}</h3>
      <ScreenFields fields={fields} locations={locations} onChange={(changes) => setFields((current) => ({ ...current, ...changes }))} />
      <ScreenPreview screen={fields} />
      {error && <p className="alert">{error}</p>}
      <div className="actions">
        <button type="submit" className="primary small">Opslaan</button>
        <button type="button" className="quiet small" onClick={onCancel}>Annuleren</button>
      </div>
    </form>
  )
}
