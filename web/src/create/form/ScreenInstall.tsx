// The options for an installation by an AI.

import type { Order } from '../createApi'

interface Props {
  order: Order
  onChange: (changes: Partial<Order>) => void
}

/** What a desktop system asks at least; a smaller size that was typed is raised to this. */
const AT_LEAST = { memoryMb: 4096, diskGb: 30 }

/** Let an AI work the installer, for a system without an answer file. */
export function ScreenInstall({ order, onChange }: Props) {
  function choose(byAi: boolean) {
    const sizes = byAi ? { count: 1, memoryMb: Math.max(order.memoryMb ?? 0, AT_LEAST.memoryMb), diskGb: Math.max(order.diskGb ?? 0, AT_LEAST.diskGb) } : {}
    onChange({ byAi, ...sizes })
  }

  return (
    <>
      <label className="create__check">
        <input type="checkbox" checked={order.byAi} onChange={(event) => choose(event.target.checked)} />
        De AI installeert (experimenteel)
      </label>
      {order.byAi && (
        <>
          <label className="create__check">
            <input type="checkbox" checked={order.desktop} onChange={(event) => onChange({ desktop: event.target.checked })} />
            Met grafisch bureaublad
          </label>
          <label className="create__check">
            <input type="checkbox" checked={order.ssh} onChange={(event) => onChange({ ssh: event.target.checked })} />
            SSH-server installeren
          </label>
          <label>
            Extra aanwijzingen voor de AI
            <textarea rows={3} maxLength={500} value={order.hints} placeholder="bv. kies Nederlands als taal"
              onChange={(event) => onChange({ hints: event.target.value })} />
          </label>
          <p className="muted">
            Een AI met vision bedient het scherm van de nieuwe VM, één VM per keer. Reken op 20 tot 60 minuten; het kan
            mislukken. Gebruiker en wachtwoord kies je op de kaart. Zet geen wachtwoorden in de aanwijzingen: die gaan
            naar de AI-server. Kies een tijdelijk wachtwoord en verander het daarna: klikt de AI in een verkeerd veld, dan staat het leesbaar op het scherm.
          </p>
        </>
      )}
    </>
  )
}
