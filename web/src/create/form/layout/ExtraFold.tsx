// The folded part with the less used settings.

import type { Order } from '../../createApi'
import { KeyboardField } from '../KeyboardField'
import { NestingField } from '../NestingField'
import { NumberField } from '../NumberField'
import { Fold } from './Fold'

interface Props {
  order: Order
  /** Whether the layout of a new VM can be set. */
  hasKeyboard: boolean
  onChange: (changes: Partial<Order>) => void
}

export function ExtraFold({ order, hasKeyboard, onChange }: Props) {
  const isStartOptional = !order.auto && !order.byAi
  const chosen = [order.firstId && `vanaf nummer ${order.firstId}`, !order.start && 'niet starten', order.kind === 'container' && !order.nesting && 'nesting uit']
    .filter(Boolean).join(', ')
  return (
    <Fold title="Extra" chosen={chosen}>
      <NumberField kind={order.kind} count={order.count} firstId={order.firstId} onChange={(firstId) => onChange({ firstId })} />
      {hasKeyboard && <KeyboardField value={order.keyboard} onChange={(keyboard) => onChange({ keyboard })} />}
      {order.kind === 'container' && <NestingField isOn={order.nesting} onChange={(nesting) => onChange({ nesting })} />}
      {isStartOptional && (
        <label className="create__check">
          <input type="checkbox" checked={order.start} onChange={(event) => onChange({ start: event.target.checked, ...(event.target.checked ? {} : { packages: [], script: '' }) })} />
          Meteen starten
        </label>
      )}
    </Fold>
  )
}
