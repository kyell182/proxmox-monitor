import { useState } from 'react'
import type { Guest } from '../sites/site'

/** A location can give one tag to dozens of machines; more than this are folded away. */
export const SHOWN_MACHINES = 6

export function TagMachines({ guests }: { guests: Guest[] }) {
  const [isOpen, setIsOpen] = useState(false)
  if (guests.length === 0) return <span className="muted">–</span>
  const shown = isOpen ? guests : guests.slice(0, SHOWN_MACHINES)
  const folded = guests.length - SHOWN_MACHINES
  return (
    <span className="info-machines">
      {shown.map((guest) => <span key={guest.id} className="info-machine">{guest.name}</span>)}
      {folded > 0 && (
        <button type="button" className="quiet small" aria-expanded={isOpen} onClick={() => setIsOpen(!isOpen)}>
          {isOpen ? 'Minder' : `+ ${folded} meer`}
        </button>
      )}
    </span>
  )
}
