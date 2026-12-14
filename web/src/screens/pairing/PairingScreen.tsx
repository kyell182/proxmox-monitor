import './pairing.css'
import { usePairing } from './usePairing'

/** What a tv shows while it waits to be coupled. */
export function PairingScreen({ onPaired }: { onPaired: (token: string) => void }) {
  const { code, error } = usePairing(onPaired)
  return (
    <main className="pairing">
      <h1>Deze tv koppelen</h1>
      <p className="pairing__code">{code ?? '······'}</p>
      <p>Open op je pc of telefoon <strong>Instellingen → Schermen</strong>, klik bij een scherm op <strong>Tv koppelen</strong> en typ deze code.</p>
      {error && <p className="alert">{error}</p>}
    </main>
  )
}
