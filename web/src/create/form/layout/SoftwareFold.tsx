// The folded part about software.

import type { Order } from '../../createApi'
import { SoftwareFields } from '../SoftwareFields'
import { Fold } from './Fold'

interface Props {
  order: Order
  canExercise: boolean
  onChange: (changes: Partial<Order>) => void
}

export function SoftwareFold({ order, canExercise, onChange }: Props) {
  const count = order.packages.length
  const chosen = [count && `${count} ${count === 1 ? 'pakket' : 'pakketten'}`, order.script && 'eigen script'].filter(Boolean).join(', ')
  return (
    <Fold title="Software" chosen={chosen}>
      <SoftwareFields order={order} canExercise={canExercise} onChange={onChange} />
    </Fold>
  )
}
