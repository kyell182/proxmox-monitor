// Switching on and setting the second AI.

import { useState, type FormEvent } from 'react'
import { AttemptMessage } from '../AttemptMessage'
import { useAttempt } from '../useAttempt'
import { ReviewModelFields } from './ReviewModelFields'
import { HIGHEST_ATTEMPTS, saveReview, testReview, type ReviewFields, type ReviewView } from './reviewApi'

function fieldsOf({ enabled, url, model, ownRules, maxAttempts }: ReviewView): ReviewFields {
  return { enabled, url, model, key: '', ownRules, maxAttempts }
}

export function ReviewForm({ view, onSaved }: { view: ReviewView; onSaved: () => void }) {
  const [fields, setFields] = useState(() => fieldsOf(view))
  const { message, clear, attempt } = useAttempt()
  const change = (changes: Partial<ReviewFields>) => {
    setFields((current) => ({ ...current, ...changes }))
    clear()
  }
  const save = (event: FormEvent) => {
    event.preventDefault()
    void attempt(async () => { await saveReview(fields); onSaved() }, 'Opgeslagen.', 'Bezig…')
  }
  return (
    <form className="form" onSubmit={save}>
      <ReviewModelFields view={view} fields={fields} onChange={change} />
      <label>Hoogstens zoveel afgekeurde pogingen<input type="number" required min={1} max={HIGHEST_ATTEMPTS} disabled={view.attemptsFromEnvironment} value={fields.maxAttempts || ''} onChange={(event) => change({ maxAttempts: Number(event.target.value) })} /></label>
      <label>Eigen regels voor de controle (optioneel)<textarea rows={4} maxLength={2000} placeholder="Nooit poort 23 openzetten." value={fields.ownRules} onChange={(event) => change({ ownRules: event.target.value })} /></label>
      <AttemptMessage message={message} />
      <div className="actions">
        <button type="button" className="small" disabled={!fields.model} onClick={() => void attempt(() => testReview(fields), 'Het model geeft een leesbaar oordeel', 'Bezig…')}>Testen</button>
        {!fields.model && <small className="muted">Testen kan zodra er een model ingevuld is.</small>}
        <button type="submit" className="primary small">Controle opslaan</button>
      </div>
    </form>
  )
}
