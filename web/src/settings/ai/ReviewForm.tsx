import { useState, type FormEvent } from 'react'
import { ReviewModelFields } from './ReviewModelFields'
import { HIGHEST_ATTEMPTS, saveReview, testReview, type ReviewFields, type ReviewView } from './reviewApi'

interface Message {
  text: string
  isError: boolean
}

function fieldsOf({ enabled, url, model, ownRules, maxAttempts }: ReviewView): ReviewFields {
  return { enabled, url, model, key: '', ownRules, maxAttempts }
}

export function ReviewForm({ view, onSaved }: { view: ReviewView; onSaved: () => void }) {
  const [fields, setFields] = useState(() => fieldsOf(view))
  const [message, setMessage] = useState<Message | null>(null)
  const change = (changes: Partial<ReviewFields>) => {
    setFields((current) => ({ ...current, ...changes }))
    setMessage(null)
  }
  const attempt = async (action: () => Promise<unknown>, done: string) => {
    setMessage({ text: 'Bezig…', isError: false })
    try {
      await action()
      setMessage({ text: done, isError: false })
    } catch (failure) {
      setMessage({ text: (failure as Error).message, isError: true })
    }
  }
  const save = (event: FormEvent) => {
    event.preventDefault()
    void attempt(async () => { await saveReview(fields); onSaved() }, 'Opgeslagen.')
  }
  return (
    <form className="form" onSubmit={save}>
      <ReviewModelFields view={view} fields={fields} onChange={change} />
      <label>Hoogstens zoveel afgekeurde pogingen<input type="number" required min={1} max={HIGHEST_ATTEMPTS} disabled={view.attemptsFromEnvironment} value={fields.maxAttempts || ''} onChange={(event) => change({ maxAttempts: Number(event.target.value) })} /></label>
      <label>Eigen regels voor de controle (optioneel)<textarea rows={4} maxLength={2000} placeholder="Nooit poort 23 openzetten." value={fields.ownRules} onChange={(event) => change({ ownRules: event.target.value })} /></label>
      {message && <p className={message.isError ? 'alert' : 'settings__ok'} role="status">{message.text}</p>}
      <div className="actions">
        <button type="button" className="small" disabled={!fields.model} onClick={() => void attempt(() => testReview(fields), 'Het model geeft een leesbaar oordeel')}>Testen</button>
        <button type="submit" className="primary small">Controle opslaan</button>
      </div>
    </form>
  )
}
