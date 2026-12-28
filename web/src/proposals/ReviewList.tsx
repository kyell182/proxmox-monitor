import type { Review, Verdict } from './proposalsApi'

const WHOLE: Record<Verdict, string> = { goed: 'goed', twijfel: 'twijfel', afgekeurd: 'afgekeurd' }
const MARKS: Record<Verdict, string> = { goed: '✓', twijfel: '?', afgekeurd: '✗' }

function Judgements({ judgements }: { judgements: Review['judgements'] }) {
  return (
    <ul>
      {judgements.map((judgement) => (
        <li key={judgement.criterion} className={`review__item review__item--${judgement.verdict}`}>
          <span aria-label={WHOLE[judgement.verdict]}>{MARKS[judgement.verdict]}</span>
          <span><strong>{judgement.criterion}</strong> {judgement.reason}</span>
        </li>
      ))}
    </ul>
  )
}

/** What the second AI thought. What needs a look is shown; what was fine is one click away. */
export function ReviewList({ review }: { review: Review }) {
  const remarks = review.judgements.filter((judgement) => judgement.verdict !== 'goed')
  const fine = review.judgements.filter((judgement) => judgement.verdict === 'goed')
  return (
    <div className={`review review--${review.verdict}`}>
      <p className="review__verdict">Controle door een tweede AI ({review.model}): {WHOLE[review.verdict]}</p>
      {remarks.length > 0 && <Judgements judgements={remarks} />}
      {fine.length > 0 && (
        <details>
          <summary>{fine.length} {fine.length === 1 ? 'punt' : 'punten'} in orde</summary>
          <Judgements judgements={fine} />
        </details>
      )}
    </div>
  )
}
