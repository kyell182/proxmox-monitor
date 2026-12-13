import { formatRate } from '../shared/formatFigures'
import type { Guest } from '../sites/site'
import { TagChips } from '../tags/TagChips'
import { CoresNote, DiskNote, MemoryNote } from './GuestCapacity'
import { Meter } from './Meter'

function GuestRow({ guest }: { guest: Guest }) {
  const isRunning = guest.status === 'running'
  return (
    <tr className={isRunning ? undefined : 'guest-row--stopped'}>
      <td>
        <strong>{guest.name}</strong>
        <span className="muted"> {guest.kind === 'vm' ? 'VM' : 'container'} · {guest.node}</span>
        {guest.alwaysOn && <span className="muted guest-table__always-on">altijd aan</span>}
        <TagChips tags={guest.tags} />
      </td>
      <td>
        <span className={`status status--${guest.status}`}>{isRunning ? 'Aan' : 'Uit'}</span>
      </td>
      <td>
        <Meter label={`Processor van ${guest.name}`} fraction={guest.cpu} isAvailable={isRunning} />
        <CoresNote guest={guest} />
      </td>
      <td>
        <Meter label={`Geheugen van ${guest.name}`} fraction={guest.memory} isAvailable={isRunning} />
        <MemoryNote guest={guest} />
      </td>
      <td>
        <Meter label={`Schijf van ${guest.name}`} fraction={guest.disk} isAvailable={guest.disk > 0} />
        <DiskNote guest={guest} />
      </td>
      <td className="mono">
        {isRunning ? (
          <>
            <span className="rate">↓ {formatRate(guest.downloadBitsPerSecond)}</span> <span className="rate">↑ {formatRate(guest.uploadBitsPerSecond)}</span>
          </>
        ) : '–'}
      </td>
      <td>{guest.alwaysOn ? 'Altijd aan' : ''}</td>
    </tr>
  )
}

export function GuestTable({ guests }: { guests: Guest[] }) {
  return (
    <div className="table-scroll">
      <table className="guest-table guest-table--machines">
        <thead>
          <tr>
            <th>Naam</th>
            <th>Status</th>
            <th>Processor</th>
            <th>Geheugen</th>
            <th>Schijf</th>
            <th>Verkeer</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {guests.map((guest) => <GuestRow key={guest.id} guest={guest} />)}
        </tbody>
      </table>
    </div>
  )
}
