// Keeping what is filled in as a preset.

import { useState } from 'react'
import type { Order } from '../createApi'

interface Props {
  order: Order
  /** The recipe the form was filled with; saving under that name replaces it. */
  chosen: string
  onKeep: (name: string, order: Order) => void
}

/** Below the form and folded, so that its name field is not taken for that of the machine. */
export function RecipeSave({ order, chosen, onKeep }: Props) {
  const [name, setName] = useState(chosen)

  return (
    <details className="create__save">
      <summary>Deze instellingen bewaren</summary>
      <div className="create__recipes">
        <input aria-label="Naam van de voorinstelling" placeholder="bv. Webserver voor de les" value={name} maxLength={60}
          onChange={(event) => setName(event.target.value)} />
        <button type="button" className="small" disabled={!name.trim() || !order.name} onClick={() => onKeep(name.trim(), order)}>
          Bewaar
        </button>
      </div>
      {!order.name && <p className="muted">Vul eerst hierboven de naam van de machine in.</p>}
    </details>
  )
}
