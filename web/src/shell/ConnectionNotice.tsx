// Says that the server cannot be reached.

import './shell.css'

export function ConnectionNotice({ message, hasOldFigures }: { message: string; hasOldFigures: boolean }) {
  return (
    <p className="connection-notice" role="alert">
      <strong>Geen verbinding met de server.</strong>{' '}
      {hasOldFigures ? 'De cijfers hieronder kunnen verouderd zijn. ' : ''}
      <span className="muted">{message}</span>
    </p>
  )
}
