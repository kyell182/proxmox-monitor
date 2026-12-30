// The model of the second AI.

import type { ReviewFields, ReviewView } from './reviewApi'

interface Props {
  view: ReviewView
  fields: ReviewFields
  onChange: (changes: Partial<ReviewFields>) => void
}

/** Which model reviews: fixed in server/.env, or typed here. */
export function ReviewModelFields({ view, fields, onChange }: Props) {
  if (view.modelFromEnvironment) {
    return <p>Aan en ingesteld in <code>server/.env</code>: model <code>{view.model}</code>. Haal <code>REVIEW_MODEL</code> daar weg om het hier in te stellen.</p>
  }
  return (
    <>
      <label className="inline"><input type="checkbox" checked={fields.enabled} onChange={(event) => onChange({ enabled: event.target.checked })} />Elk voorstel laten controleren</label>
      <label>Model (liefst een sterker en ander model dan de assistent)<input required={fields.enabled} value={fields.model} onChange={(event) => onChange({ model: event.target.value })} /></label>
      <label>URL van de AI-server (leeg: dezelfde als de assistent)<input type="url" value={fields.url} onChange={(event) => onChange({ url: event.target.value })} /></label>
      {fields.url && (
        <label>
          Sleutel
          <input type="password" autoComplete="new-password" value={fields.key} placeholder={view.hasKey ? 'Bewaard; leeg laten houdt hem' : ''} onChange={(event) => onChange({ key: event.target.value })} />
        </label>
      )}
    </>
  )
}
