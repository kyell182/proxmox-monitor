import type { Review, Verdict } from './proposalsApi'

const WHOLE: Record<Verdict, string> = { goed: 'goed', twijfel: 'twijfel', afgekeurd: 'afgekeurd' }
const MARKS: Record<Verdict, string> = { goed: '✓', twijfel: '?', afgekeurd: '✗' }

/** What the second AI thought, per criterion. Open unless everything was fine. */
export function ReviewList({ review }: { review: Review }) {
  return (
    <details className={`review review--${review.verdict}`} open={review.verdict !== 'goed'}>
      <summary>Controle door een tweede AI ({review.model}): {WHOLE[review.verdict]}</summary>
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
