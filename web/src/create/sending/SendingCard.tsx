// Shown while a filled in form is being turned into a proposal.

import { JudgedItem } from '../../proposals/review/JudgedItem'
import type { Sending } from './useSending'

interface Props {
  sending: Sending
  onRetry: () => void
  onClose: () => void
}

/** Stands where the proposal will appear, or says why there is none. */
export function SendingCard({ sending: { order, error, rejected }, onRetry, onClose }: Props) {
  return (
    <div className="proposal proposal--sending" role="status">
      <p className="proposal__title">{order.count} × {order.name}</p>
      {!error && (
        <>
          <div className="proposal__bar" aria-hidden="true">
            <span className="proposal__bar-busy" style={{ width: '100%' }} />
          </div>
          <p className="muted">Voorstel wordt gemaakt en gecontroleerd…</p>
        </>
      )}
      {error && (
        <>
          <p className="proposal__warning">{error}</p>
          {rejected && (
            <div className="review">
              <ul>{rejected.map((judgement) => <JudgedItem key={judgement.criterion} judgement={judgement} />)}</ul>
            </div>
          )}
          <div className="actions">
            <button type="button" className="small" onClick={onRetry}>Terug naar het formulier</button>
            <button type="button" className="small quiet" onClick={onClose}>Weg</button>
          </div>
        </>
      )}
    </div>
  )
}
