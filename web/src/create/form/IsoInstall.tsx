import type { Order } from '../createApi'
import { KeyboardField } from './KeyboardField'

interface Props {
  order: Order
  /** Whether the monitor can hand a VM its answers. */
  canAuto: boolean
  onChange: (changes: Partial<Order>) => void
}

/** Walk through the installer yourself, or let Ubuntu Server or Debian install by itself. */
export function IsoInstall({ order, canAuto, onChange }: Props) {
  const auto = canAuto && order.auto
  return (
    <>
      {canAuto && (
        <label className="create__check">
          <input type="checkbox" checked={order.auto} onChange={(event) => onChange({ auto: event.target.checked, start: true, ...(event.target.checked ? {} : { fixedAddress: null }) })} />
          Automatisch installeren (Ubuntu Server of Debian netinst)
        </label>
      )}
      {auto && <KeyboardField value={order.keyboard} onChange={(keyboard) => onChange({ keyboard })} />}
      <p className="muted">
        {auto ? 'Elke VM installeert zichzelf; reken op een kwartier per VM. Het account kies je op de kaart.'
          : 'Je doorloopt de installatie zelf: op de kaart komt per VM een knop naar de console.'}
      </p>
    </>
  )
}
