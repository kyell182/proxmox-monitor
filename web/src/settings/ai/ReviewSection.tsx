import { useValue } from '../useValue'
import { ReviewForm } from './ReviewForm'
import { readReview } from './reviewApi'

/** The second AI that checks every proposal before a person decides. */
export function ReviewSection() {
  const { value: view, error, reload } = useValue(readReview)
  if (!view && !error) return null
  return (
    <section className="card">
      <h2>Controle door een tweede AI</h2>
      <p className="muted">Elk voorstel gaat eerst langs dit model: klopt het met de vraag, en is het veilig? Wat wordt afgekeurd, kan niemand goedkeuren. Goedkeuren blijft de knop van een beheerder. Is de controle aan en niet bereikbaar, dan komen er geen voorstellen.</p>
      {error && <p className="alert">{error}</p>}
      {view && <ReviewForm view={view} onSaved={() => void reload()} />}
    </section>
  )
}
