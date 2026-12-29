import { JudgedItem, VERDICT_WORDS } from './JudgedItem'
import type { Review } from '../proposalsApi'

/** What the second AI thought. One line with the verdict and the score. Opened: what needs a look comes first,
 * what is fine is only its name until someone asks why. */
export function ReviewList({ review }: { review: Review }) {
  const fine = review.judgements.filter((judgement) => judgement.verdict === 'goed')
  const doubts = review.judgements.filter((judgement) => judgement.verdict !== 'goed')
  return (
    <details className={`review review--${review.verdict}`}>
      <summary>Controle door een tweede AI: {VERDICT_WORDS[review.verdict]} · {fine.length}/{review.judgements.length} in orde</summary>
      {doubts.length > 0 && <ul>{doubts.map((judgement) => <JudgedItem key={judgement.criterion} judgement={judgement} />)}</ul>}
      {fine.length > 0 && (
        <>
          <p className="review__chips">{fine.map((judgement) => <span key={judgement.criterion}>{judgement.criterion}</span>)}</p>
          <details className="review__why">
            <summary>Waarom in orde</summary>
            <ul>{fine.map((judgement) => <JudgedItem key={judgement.criterion} judgement={judgement} />)}</ul>
          </details>
        </>
      )}
      <p className="review__model">Gecontroleerd door {review.model}</p>
    </details>
  )
}
