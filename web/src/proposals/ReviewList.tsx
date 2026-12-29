import type { Review, Verdict } from './proposalsApi'

const WHOLE: Record<Verdict, string> = { goed: 'goed', twijfel: 'twijfel', afgekeurd: 'afgekeurd' }
const MARKS: Record<Verdict, string> = { goed: '✓', twijfel: '?', afgekeurd: '✗' }

function Judged({ judgement }: { judgement: Review['judgements'][number] }) {
  return (
    <li className={`review__item review__item--${judgement.verdict}`}>
      <span className="review__mark" aria-label={WHOLE[judgement.verdict]}>{MARKS[judgement.verdict]}</span>
      <span><strong>{judgement.criterion}</strong><span className="review__reason">{judgement.reason}</span></span>
    </li>
  )
}

/** What the second AI thought. One line with the verdict and the score. Opened: what needs a look comes first,
 * what is fine is only its name until someone asks why. */
export function ReviewList({ review }: { review: Review }) {
  const fine = review.judgements.filter((judgement) => judgement.verdict === 'goed')
  const doubts = review.judgements.filter((judgement) => judgement.verdict !== 'goed')
  return (
    <details className={`review review--${review.verdict}`}>
      <summary>Controle door een tweede AI: {WHOLE[review.verdict]} · {fine.length}/{review.judgements.length} in orde</summary>
      {doubts.length > 0 && <ul>{doubts.map((judgement) => <Judged key={judgement.criterion} judgement={judgement} />)}</ul>}
      {fine.length > 0 && (
        <>
          <p className="review__chips">{fine.map((judgement) => <span key={judgement.criterion}>{judgement.criterion}</span>)}</p>
          <details className="review__why">
            <summary>Waarom in orde</summary>
            <ul>{fine.map((judgement) => <Judged key={judgement.criterion} judgement={judgement} />)}</ul>
          </details>
        </>
      )}
      <p className="review__model">Gecontroleerd door {review.model}</p>
    </details>
  )
}
