import type { Order } from '../createApi'
import { KeyboardField } from './KeyboardField'

interface Props {
  order: Order
  /** Whether the monitor can hand a VM its answers, and knows the installer of this ISO. */
  canAuto: boolean
  onChange: (changes: Partial<Order>) => void
}

/** Walk through the installer yourself, or let the installer do it by itself. */
export function IsoInstall({ order, canAuto, onChange }: Props) {
  return (
    <>
      {canAuto && (
        <label className="create__check">
          <input type="checkbox" checked={order.auto} onChange={(event) => onChange({ auto: event.target.checked, start: true })} />
          Automatisch installeren
        </label>
      )}
      {order.auto && <KeyboardField value={order.keyboard} onChange={(keyboard) => onChange({ keyboard })} />}
      <p className="muted">
        {order.auto ? 'Elke VM installeert zichzelf; reken op ongeveer een kwartier per VM. Dat is een schatting: het hangt af van je hardware en internet. Het account kies je op de kaart.'
          : 'Je doorloopt de installatie zelf: op de kaart komt per VM een knop naar de console.'}
      </p>
    </>
  )
}
