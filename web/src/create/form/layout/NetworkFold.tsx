// The folded part about the network.

import type { Options, Order } from '../../createApi'
import { AddressFields } from '../AddressFields'
import { VlanField } from '../VlanField'
import { Fold } from './Fold'

interface Props {
  order: Order
  vlans: Options['vlans']
  onChange: (changes: Partial<Order>) => void
}

export function NetworkFold({ order, vlans, onChange }: Props) {
  // A copy keeps the network of its template; an installation by hand sets its own address.
  const hasVlan = order.kind !== 'clone'
  const hasAddress = order.kind !== 'iso' || order.auto
  if (!hasVlan && !hasAddress) return null
  const chosen = [order.vlan && `VLAN ${order.vlan}`, order.fixedAddress && 'vast adres'].filter(Boolean).join(', ')
  return (
    <Fold title="Netwerk" chosen={chosen}>
      {hasVlan && <VlanField vlan={order.vlan} vlans={vlans} onChange={(vlan) => onChange({ vlan })} />}
      {hasAddress && <AddressFields fixed={order.fixedAddress} count={order.count} isCopy={order.kind === 'clone'} onChange={(fixedAddress) => onChange({ fixedAddress })} />}
    </Fold>
  )
}
