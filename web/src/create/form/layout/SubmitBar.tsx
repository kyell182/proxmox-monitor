import type { Fit } from '../../order'

/** Always in view at the bottom: whether it fits, and the button. */
export function SubmitBar({ fit }: { fit: Fit | null }) {
  return (
    <div className="create__submit">
      {fit && <p className={fit.fits ? 'muted' : 'proposal__warning'}>{fit.text}</p>}
      <button className="primary" disabled={fit?.fits === false}>Voorstel maken</button>
    </div>
  )
}
