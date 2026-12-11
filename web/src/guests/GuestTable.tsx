import { formatRate } from '../shared/formatFigures'
import type { Guest } from '../sites/site'
import { Meter } from './Meter'

function GuestRow({ guest }: { guest: Guest }) {
  const isRunning = guest.status === 'running'
  return (
    <tr className={isRunning ? undefined : 'guest-row--stopped'}>
      <td>
        <strong>{guest.name}</strong>
        <span className="muted"> {guest.kind === 'vm' ? 'VM' : 'container'} · {guest.node}</span>
      </td>
      <td>
        <span className={`status status--${guest.status}`}>{isRunning ? 'Aan' : 'Uit'}</span>
      </td>
      <td><Meter label={`Processor van ${guest.name}`} fraction={guest.cpu} isAvailable={isRunning} /></td>
      <td><Meter label={`Geheugen van ${guest.name}`} fraction={guest.memory} isAvailable={isRunning} /></td>
      <td><Meter label={`Schijf van ${guest.name}`} fraction={guest.disk} isAvailable={guest.disk > 0} /></td>
      <td className="mono">{isRunning ? `↓ ${formatRate(guest.downloadBitsPerSecond)} ↑ ${formatRate(guest.uploadBitsPerSecond)}` : '–'}</td>
      <td>{guest.alwaysOn ? 'Altijd aan' : ''}</td>
    </tr>
  )
}

export function GuestTable({ guests }: { guests: Guest[] }) {
  return (
    <div className="table-scroll">
      <table className="guest-table">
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
