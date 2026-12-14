import { useLayoutEffect, useState } from 'react'
import { GuestTable } from '../../../guests/GuestTable'
import type { Guest } from '../../../sites/site'
import { inParts } from '../../pages/guestParts'
import { useRoom } from '../scale/useRoom'

/** Used until the table is there to be measured. */
const ASSUMED_ROW = 50
/** The edges of the card and the line that says which part this is. */
const AROUND_THE_TABLE = 70

/** How high a row and the heading really are, which differs per font and per column. */
function useRowSizes(box: HTMLDivElement | null, guests: Guest[]) {
  const [sizes, setSizes] = useState({ row: ASSUMED_ROW, heading: ASSUMED_ROW })
  useLayoutEffect(() => {
    const rows = [...(box?.querySelectorAll<HTMLElement>('tbody tr') ?? [])]
    const row = Math.max(0, ...rows.map((entry) => entry.offsetHeight))
    const heading = box?.querySelector<HTMLElement>('thead')?.offsetHeight ?? 0
    // Only ever higher, so that two heights cannot keep taking each other's place.
    if (row > sizes.row || heading > sizes.heading) setSizes({ row: Math.max(row, sizes.row), heading: Math.max(heading, sizes.heading) })
  }, [box, guests, sizes])
  return sizes
}

/** As many machines as fit the block; the rest follows the next time round. */
export function GuestsBlock({ guests, round }: { guests: Guest[]; round: number }) {
  const { ref, height } = useRoom()
  const { row, heading } = useRowSizes(ref.current, guests)
  const parts = inParts(guests, Math.max(1, Math.floor((height - heading - AROUND_THE_TABLE) / row)))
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
