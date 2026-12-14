import { GuestTable } from '../../guests/GuestTable'
import type { Guest } from '../../sites/site'
import { inParts } from '../pages/guestParts'
import { useRoom } from './useRoom'

/** The heading of the table and the edges around it. */
const AROUND_THE_ROWS = 80
const ROW_HEIGHT = 50

/** As many machines as fit the block; the rest follows the next time round. */
export function GuestsBlock({ guests, round }: { guests: Guest[]; round: number }) {
  const { ref, height } = useRoom()
  const parts = inParts(guests, Math.max(1, Math.floor((height - AROUND_THE_ROWS) / ROW_HEIGHT)))
  const part = round % parts.length
  return (
    <div ref={ref} className="screen-tile__fill">
      <section className="card">
        <GuestTable guests={parts[part]} />
        {parts.length > 1 && <p className="muted screen-tile__part">{part + 1} van {parts.length}</p>}
      </section>
    </div>
  )
}
