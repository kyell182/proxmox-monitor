// One line of the check by the second AI.

import type { Review, Verdict } from '../proposalsApi'

export const VERDICT_WORDS: Record<Verdict, string> = { goed: 'goed', twijfel: 'twijfel', afgekeurd: 'afgekeurd' }
const MARKS: Record<Verdict, string> = { goed: '✓', twijfel: '?', afgekeurd: '✗' }

/** One criterion of the second AI, with its reason. */
export function JudgedItem({ judgement }: { judgement: Review['judgements'][number] }) {
  return (
    <li className={`review__item review__item--${judgement.verdict}`}>
      <span className="review__mark" aria-label={VERDICT_WORDS[judgement.verdict]}>{MARKS[judgement.verdict]}</span>
      <span><strong>{judgement.criterion}</strong><span className="review__reason">{judgement.reason}</span></span>
    </li>
  )
}
