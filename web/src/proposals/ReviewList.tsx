import type { Review, Verdict } from './proposalsApi'

const WHOLE: Record<Verdict, string> = { goed: 'goed', twijfel: 'twijfel', afgekeurd: 'afgekeurd' }
const MARKS: Record<Verdict, string> = { goed: '✓', twijfel: '?', afgekeurd: '✗' }

/** What the second AI thought. One line with the verdict and the score; the criteria open on a click. */
export function ReviewList({ review }: { review: Review }) {
  const fine = review.judgements.filter((judgement) => judgement.verdict === 'goed').length
  return (
    <details className={`review review--${review.verdict}`}>
      <summary>Controle door een tweede AI: {WHOLE[review.verdict]} · {fine}/{review.judgements.length} in orde</summary>
      <p className="review__model">Gecontroleerd door {review.model}</p>
      <ul>
        {review.judgements.map((judgement) => (
          <li key={judgement.criterion} className={`review__item review__item--${judgement.verdict}`}>
            <span aria-label={WHOLE[judgement.verdict]}>{MARKS[judgement.verdict]}</span>
            <span><strong>{judgement.criterion}</strong> {judgement.reason}</span>
          </li>
        ))}
      </ul>
    </details>
  )
}
